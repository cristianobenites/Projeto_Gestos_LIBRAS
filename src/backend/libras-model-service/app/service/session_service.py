# app/service/session_service.py
from __future__ import annotations

from typing import Dict, Optional

from fastapi import HTTPException

from app.common.enums import Language, SessionType
from app.common.exceptions import DetectorNotRunningError
from app.model.session import RecognitionSession
from app.service.vision_service import VisionService


class SessionService:
    """
    Gerencia sessões de aprendizado (type=text / type=word) por linguagem.
    Cada sessão usa as predições do VisionService para evoluir o estado.
    """

    def __init__(self, vision_service: VisionService) -> None:
        self._vision_service = vision_service
        # Uma sessão por linguagem (simplificado)
        self._sessions: Dict[Language, RecognitionSession] = {}

    def start_session(
        self,
        language: Language,
        session_type: SessionType,
        tokens: list[str],
        letters_by_token: list[list[str]],
    ) -> RecognitionSession:
        session = RecognitionSession(
            language=language,
            type=session_type,
            tokens=tokens,
            letters_by_token=letters_by_token,
        )
        self._sessions[language] = session
        return session

    def get_session(self, language: Language) -> RecognitionSession:
        session = self._sessions.get(language)
        if not session:
            raise HTTPException(
                status_code=404,
                detail=f"Nenhuma sessão ativa para linguagem {language.value}.",
            )
        return session

    def stop_session(self, language: Language) -> dict:
        session = self.get_session(language)
        final = session.build_final_result()
        # remove a sessão
        del self._sessions[language]
        return final

    def update_and_get_progress(self, language: Language) -> dict:
        """
        Consulta a última predição do VisionService para a linguagem,
        atualiza a sessão e retorna o snapshot de progresso.
        """
        session = self.get_session(language)

        # pega predição atual do modelo
        try:
            pred = self._vision_service.get_latest_prediction(language)
        except DetectorNotRunningError as e:
            # podemos propagar como 409
            raise HTTPException(status_code=409, detail=str(e))

        # atualiza sessão com essa predição
        session.update_with_prediction(pred)
        # devolve o snapshot
        return session.build_progress_payload()
