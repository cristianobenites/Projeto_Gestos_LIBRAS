# app/service/vision_service.py
from __future__ import annotations

from typing import Dict, Optional

from fastapi import HTTPException
from app.common.config import MODEL_CONFIG
from app.common.enums import Language
from app.common.exceptions import ModelNotConfiguredError, DetectorNotRunningError
from app.model.vision_detector import RealtimeHandDetector


class VisionService:
    """
    Orquestra os detectores por linguagem.
    - Carrega um RealtimeHandDetector para cada linguagem que for usada.
    - Permite iniciar/parar captura e obter predições por linguagem.
    """

    def __init__(self) -> None:
        self._detectors: Dict[Language, RealtimeHandDetector] = {}

    def _get_or_create_detector(self, language: Language) -> RealtimeHandDetector:
        if language not in MODEL_CONFIG:
            raise ModelNotConfiguredError(f"Nenhum modelo configurado para linguagem {language.value}")

        if language in self._detectors:
            return self._detectors[language]

        cfg = MODEL_CONFIG[language]
        detector = RealtimeHandDetector(
            weights_dir=cfg["weights_dir"],
            model_name=cfg["model_name"],
            label_encoder_name=cfg["label_encoder_name"],
        )
        self._detectors[language] = detector
        return detector

    # ---- API principal ----
    def start_capture(
        self,
        language: Language,
        camera_index: int,
        target_fps: int = 30,
        width: int | None = None,
        height: int | None = None,
    ) -> None:
        detector = self._get_or_create_detector(language)
        detector.start(
            camera_index=camera_index,
            target_fps=target_fps,
            width=width,
            height=height,
        )

    def stop_capture(self, language: Language) -> None:
        detector = self._detectors.get(language)
        if detector:
            detector.stop()

    def get_latest_prediction(self, language: Language) -> Optional[dict]:
        detector = self._detectors.get(language)
        if detector is None or not detector.is_running():
            raise DetectorNotRunningError(f"Detector para linguagem {language.value} não está rodando.")
        return detector.get_latest_prediction()

    def get_latest_jpeg(self, language: Language, quality: int = 85) -> Optional[bytes]:
        detector = self._detectors.get(language)
        if detector is None or not detector.is_running():
            raise DetectorNotRunningError(f"Detector para linguagem {language.value} não está rodando.")
        return detector.get_latest_jpeg(quality=quality)

    def is_running(self, language: Language) -> bool:
        detector = self._detectors.get(language)
        return bool(detector and detector.is_running())
