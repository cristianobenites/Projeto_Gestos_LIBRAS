# app/service/session_service.py
from __future__ import annotations

from typing import Dict

from fastapi import HTTPException

from app.common.enums import Language, SessionType
from app.common.exceptions import DetectorNotRunningError
from app.model.session import Session
from app.service.vision_service import VisionService


class SessionService:
    """
    Gerencia sessões de aprendizado (text / word) por linguagem.
    Cada sessão é atualizada com base nas predições do VisionService.
    """

    def __init__(self, vision_service: VisionService) -> None:
        self._vision_service = vision_service
        self._sessions: Dict[Language, Session] = {}

    # ---------------- SESSION START ----------------
    def start_session(
        self,
        language: Language,
        session_type: SessionType,
        tokens: list[str],
        letters_by_token: list[list[str]],
    ) -> Session:

        session = Session(
            language=language,
            type=session_type,
            tokens=tokens,
            letters_by_token=letters_by_token,
        )

        self._sessions[language] = session
        return session

    # ---------------- GET SESSION ----------------
    def get_session(self, language: Language) -> Session:
        session = self._sessions.get(language)
        if not session:
            raise HTTPException(
                status_code=404,
                detail=f"Nenhuma sessão ativa para linguagem {language.value}.",
            )
        return session

    # ---------------- STOP SESSION ----------------
    def stop_session(self, language: Language) -> dict:
        session = self.get_session(language)
        final = session.build_final_result()
        del self._sessions[language]
        return final

    # ---------------- UPDATE + GET PROGRESS ----------------
    def update_and_get_progress(self, language: Language) -> dict:
        """
        Lê a última predição do VisionService,
        atualiza o RecognitionSession,
        retorna progresso detalhado.
        """
        session = self.get_session(language)

        try:
            pred = self._vision_service.get_latest_prediction(language)
        except DetectorNotRunningError as e:
            raise HTTPException(status_code=409, detail=str(e))

        # Predição pode ser None (sem mão detectada)
        session.handle_prediction(
            label=pred["label"] if pred else None,
            confidence=pred["confidence"] if pred else 0.0,
            ts=pred["timestamp"] if pred else None,
        )

        return session.build_progress()
