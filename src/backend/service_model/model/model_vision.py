from __future__ import annotations
import os
import time
import threading
from collections import deque
from typing import Optional, Dict, List, Tuple

import cv2
import numpy as np
import mediapipe as mp
import tensorflow as tf
import joblib


class RealtimeHandDetector:
    """
    Stream em tempo real com detecção de mão (MediaPipe) + classificação (TensorFlow).
    Compatível com endpoints que usam: start/stop/is_running/get_latest_jpeg/get_latest_prediction/list_cameras.

    Predição frame-a-frame (1x63): extrai 21 landmarks (x,y,z) -> vetor 63 e usa o último frame.
    """

    def __init__(
        self,
        weights_dir: str = "weights",
        model_name: str = "modelo_libras_cnn.h5",
        label_encoder_name: str = "label_encoder_libras.pkl",
        sequence_len: int = 15,       # mantido por compatibilidade (histórico)
        target_fps: int = 30,
        jpeg_quality: int = 85,
        init_countdown_seconds: int = 3,  # << novo: contagem antes de identificar
    ):
        self.weights_dir = weights_dir
        self.model_path = os.path.join(weights_dir, model_name)
        self.le_path = os.path.join(weights_dir, label_encoder_name)

        if not os.path.exists(self.model_path):
            raise FileNotFoundError(f"Modelo não encontrado: {self.model_path}")
        if not os.path.exists(self.le_path):
            raise FileNotFoundError(f"LabelEncoder não encontrado: {self.le_path}")

        self.model: tf.keras.Model = tf.keras.models.load_model(self.model_path)
        self.le = joblib.load(self.le_path)

        self.mp_hands = mp.solutions.hands
        self.mp_drawing = mp.solutions.drawing_utils
        self.hands = None  # será criado no start()

        # captura
        self._cap: Optional[cv2.VideoCapture] = None
        self._backend_flag = cv2.CAP_DSHOW
        self._thread: Optional[threading.Thread] = None
        self._running = threading.Event()

        # buffers e config
        self.sequence_len = sequence_len
        self.sequence = deque(maxlen=sequence_len)
        self.target_fps = max(5, min(int(target_fps), 60))
        self.jpeg_quality = max(50, min(int(jpeg_quality), 95))

        # estado compartilhado
        self._last_frame = None
        self._last_pred: Optional[Dict] = None
        self._lock = threading.Lock()

        # thresholds / init
        self.conf_threshold = 0.50
        self.init_countdown_seconds = max(0, int(init_countdown_seconds))
        self._init_deadline: float = 0.0  # timestamp até quando mostrar contagem

    # -------------------------
    # CONTROLE
    # -------------------------
    def is_running(self) -> bool:
        return self._running.is_set()

    def start(
        self,
        camera_index: int = 0,
        width: Optional[int] = None,
        height: Optional[int] = None,
        warmup_seconds: float = 0.3,
        target_fps: Optional[int] = None,
    ):
        if self.is_running():
            if target_fps:
                self.target_fps = max(5, min(int(target_fps), 60))
            return

        if target_fps:
            self.target_fps = max(5, min(int(target_fps), 60))

        cap = cv2.VideoCapture(camera_index, self._backend_flag)
        if not cap.isOpened():
            cap.release()
            cap = cv2.VideoCapture(camera_index)
            if not cap.isOpened():
                cap.release()
                raise RuntimeError(f"Não foi possível abrir a câmera (index={camera_index}).")

        if width is not None:
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
        if height is not None:
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)

        self._cap = cap

        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.5,
        )

        self.sequence.clear()
        with self._lock:
            self._last_frame = None
            self._last_pred = None

        # define o prazo da contagem (mostramos overlay e NÃO fazemos predição nesse período)
        self._init_deadline = time.time() + self.init_countdown_seconds

        self._running.set()

        def _loop():
            # aquecimento
            t0 = time.time()
            while time.time() - t0 < warmup_seconds and self._running.is_set():
                self._cap.read()

            frame_interval = 1.0 / self.target_fps
            next_ts = time.time()

            while self._running.is_set():
                ok, frame = self._cap.read()
                if not ok or frame is None:
                    next_ts += frame_interval
                    time.sleep(max(0, next_ts - time.time()))
                    continue

                annotated, pred = self._process_frame(frame)

                with self._lock:
                    self._last_frame = annotated
                    if pred is not None:
                        self._last_pred = pred

                next_ts += frame_interval
                sleep_left = next_ts - time.time()
                if sleep_left > 0:
                    time.sleep(sleep_left)

        self._thread = threading.Thread(target=_loop, daemon=True)
        self._thread.start()

    def stop(self):
        if not self.is_running():
            return
        self._running.clear()
        try:
            if self._thread:
                self._thread.join(timeout=2.0)
        finally:
            self._thread = None
            if self.hands:
                try:
                    self.hands.close()
                except Exception:
                    pass
                self.hands = None
            if self._cap:
                try:
                    self._cap.release()
                except Exception:
                    pass
                self._cap = None
            with self._lock:
                self._last_frame = None
                self._last_pred = None
            self.sequence.clear()

    # -------------------------
    # PROCESSAMENTO DE FRAME
    # -------------------------
    def _extract_keypoints_and_draw(self, frame) -> Tuple[Optional[List[float]], np.ndarray]:
        """
        Retorna (keypoints (63 floats) ou None, frame_annotado).
        """
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        result = self.hands.process(frame_rgb) if self.hands else None

        annotated = frame.copy()
        kps = None
        if result and result.multi_hand_landmarks:
            hand_landmarks = result.multi_hand_landmarks[0]
            self.mp_drawing.draw_landmarks(annotated, hand_landmarks, self.mp_hands.HAND_CONNECTIONS)

            kps = []
            for lm in hand_landmarks.landmark:
                kps.extend([lm.x, lm.y, lm.z])

        return kps, annotated

    def _process_frame(self, frame) -> Tuple[np.ndarray, Optional[Dict]]:
        """
        Retorna (frame_annotado, pred_dict ou None).
        pred_dict: {"label": str, "confidence": float, "timestamp": float}
        """

        now = time.time()
        kps, annotated = self._extract_keypoints_and_draw(frame)

        # --------- FASE DE CONTAGEM INICIAL ----------
        if now < self._init_deadline:
            # durante a contagem, não fazemos predição; apenas guia visual
            remaining = max(0, int(round(self._init_deadline - now)))
            msg = f"Iniciando em {remaining}s... Posicione a mão"
            cv2.putText(annotated, msg, (10, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.1, (0, 215, 255), 3, cv2.LINE_AA)
            # limpamos histórico para começar "limpo" após a contagem
            self.sequence.clear()
            return annotated, None

        # --------- APÓS A CONTAGEM: PODE IDENTIFICAR ----------
        if kps is not None:
            self.sequence.append(kps)

            # usa APENAS o último frame (1x63) — compatível com o modelo CNN/Dense
            last_frame = np.expand_dims(np.array(self.sequence[-1], dtype=np.float32), axis=0)
            preds = self.model.predict(last_frame, verbose=0)

            pred_class = int(np.argmax(preds[0]))
            conf = float(preds[0][pred_class])
            label = self.le.inverse_transform([pred_class])[0]

            color = (0, 200, 0) if conf >= self.conf_threshold else (0, 165, 255)
            txt = f"Letra: {label} ({conf*100:.1f}%)"
            cv2.putText(annotated, txt, (10, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.1, color, 3, cv2.LINE_AA)

            return annotated, {"label": label, "confidence": conf, "timestamp": time.time()}

        else:
            # sem mão detectada
            cv2.putText(annotated, "Nenhuma mao detectada", (10, 40),
                        cv2.FONT_HERSHEY_SIMPLEX, 1.1, (50, 50, 255), 3, cv2.LINE_AA)
            return annotated, None

    # -------------------------
    # SAÍDAS
    # -------------------------
    def get_latest_jpeg(self, quality: Optional[int] = None) -> Optional[bytes]:
        q = self.jpeg_quality if quality is None else max(50, min(int(quality), 95))
        with self._lock:
            frame = None if self._last_frame is None else self._last_frame.copy()
        if frame is None:
            return None
        ok, buf = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, q])
        if not ok:
            return None
        return buf.tobytes()

    def get_latest_prediction(self) -> Optional[Dict]:
        with self._lock:
            return None if self._last_pred is None else dict(self._last_pred)

    @staticmethod
    def list_cameras(max_index: int = 10) -> List[Dict]:
        found: List[Dict] = []
        for idx in range(max_index):
            backend_used = None
            cap = cv2.VideoCapture(idx, cv2.CAP_DSHOW)
            if not cap.isOpened():
                cap.release()
                cap = cv2.VideoCapture(idx)
                if not cap.isOpened():
                    cap.release()
                    continue
            else:
                backend_used = "CAP_DSHOW"

            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 0)
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0)
            cap.release()
            found.append({
                "index": idx,
                "backend": backend_used or "default",
                "width": width,
                "height": height
            })
        return found
