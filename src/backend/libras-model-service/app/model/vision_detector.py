# app/model/vision_detector.py
from __future__ import annotations

import os
import threading
import time
from typing import Optional, Dict, List, Tuple

import cv2
import numpy as np
import mediapipe as mp
import tensorflow as tf
import joblib


class RealtimeHandDetector:
    """
    Detector otimizado:
    - NÃO DESENHA KEYPOINTS (para vídeo limpo)
    - Mantém última predição + frame
    - Específico para uso dentro da SessionService e VisionService
    """

    def __init__(
        self,
        weights_dir: str,
        model_name: str,
        label_encoder_name: str,
        target_fps: int = 30,
        jpeg_quality: int = 85,
        min_detection_confidence: float = 0.7,
        min_tracking_confidence: float = 0.5,
        conf_threshold: float = 0.5,
    ) -> None:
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
        self.hands = None

        self._cap: Optional[cv2.VideoCapture] = None
        self._thread = None
        self._running = threading.Event()

        self.target_fps = max(5, min(int(target_fps), 60))
        self.jpeg_quality = max(50, min(int(jpeg_quality), 95))
        self.min_detection_confidence = min_detection_confidence
        self.min_tracking_confidence = min_tracking_confidence
        self.conf_threshold = conf_threshold

        self._lock = threading.Lock()
        self._last_frame: Optional[np.ndarray] = None
        self._last_pred: Optional[Dict] = None

    # -------------------------------------------------------------------
    def is_running(self) -> bool:
        return self._running.is_set()

    # -------------------------------------------------------------------
    def start(
        self,
        camera_index: int,
        target_fps: int = None,
        width: int | None = None,
        height: int | None = None,
        warmup_seconds: float = 0.3,
    ) -> None:
        if self.is_running():
            if target_fps:
                self.target_fps = max(5, min(int(target_fps), 60))
            return

        if target_fps:
            self.target_fps = max(5, min(int(target_fps), 60))

        cap = cv2.VideoCapture(camera_index, cv2.CAP_DSHOW)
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
            min_detection_confidence=self.min_detection_confidence,
            min_tracking_confidence=self.min_tracking_confidence,
        )

        with self._lock:
            self._last_frame = None
            self._last_pred = None

        self._running.set()

        def loop():
            t0 = time.time()
            while time.time() - t0 < warmup_seconds and self._running.is_set():
                self._cap.read()

            interval = 1.0 / self.target_fps
            next_t = time.time()

            while self._running.is_set():
                ok, frame = self._cap.read()
                if not ok:
                    next_t += interval
                    time.sleep(max(0, next_t - time.time()))
                    continue

                annotated, pred = self._process_frame(frame)

                with self._lock:
                    self._last_frame = annotated
                    if pred:
                        self._last_pred = pred

                next_t += interval
                time.sleep(max(0, next_t - time.time()))

        self._thread = threading.Thread(target=loop, daemon=True)
        self._thread.start()

    # -------------------------------------------------------------------
    def stop(self) -> None:
        if not self.is_running():
            return
        self._running.clear()

        if self._thread:
            self._thread.join(timeout=2)
        self._thread = None

        if self.hands:
            try:
                self.hands.close()
            except:
                pass
        self.hands = None

        if self._cap:
            self._cap.release()
        self._cap = None

        with self._lock:
            self._last_frame = None
            self._last_pred = None

    # -------------------------------------------------------------------
    def _extract_keypoints(self, frame: np.ndarray):
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(rgb) if self.hands else None

        if not results or not results.multi_hand_landmarks:
            return None

        lm = results.multi_hand_landmarks[0]
        kpts = []
        for p in lm.landmark:
            kpts.extend([p.x, p.y, p.z])
        return kpts

    # -------------------------------------------------------------------
    def _process_frame(self, frame: np.ndarray):
        now = time.time()
        keypoints = self._extract_keypoints(frame)

        annotated = frame  # sem desenho de keypoints

        if keypoints is None:
            return annotated, None

        x = np.expand_dims(np.array(keypoints, dtype=np.float32), axis=0)
        preds = self.model.predict(x, verbose=0)
        idx = int(np.argmax(preds[0]))
        conf = float(preds[0][idx])
        label = self.le.inverse_transform([idx])[0]

        pred = {
            "label": label,
            "confidence": conf,
            "timestamp": now,
        }
        return annotated, pred

    # -------------------------------------------------------------------
    def get_latest_prediction(self):
        with self._lock:
            return None if self._last_pred is None else dict(self._last_pred)

    def get_latest_jpeg(self, quality=None):
        q = self.jpeg_quality if quality is None else max(50, min(int(quality), 95))
        with self._lock:
            frame = None if self._last_frame is None else self._last_frame.copy()
        if frame is None:
            return None

        ok, buf = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, q])
        if not ok:
            return None
        return buf.tobytes()
