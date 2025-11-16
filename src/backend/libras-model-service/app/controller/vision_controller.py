# app/controller/vision_controller.py
from __future__ import annotations

from typing import Literal, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse, JSONResponse
from pydantic import BaseModel, Field

from app.common.enums import Language
from app.common.exceptions import DetectorNotRunningError, ModelNotConfiguredError
from app.service.vision_service import VisionService
from app.common.enums import Language, SessionType
from app.service.session_service import SessionService

router = APIRouter(prefix="/vision", tags=["vision"])


# Dependência simples para injetar o serviço (singleton na mão no main)
def get_vision_service() -> VisionService:
    from app.main import vision_service  # import lazy para evitar ciclo
    return vision_service

def get_session_service() -> SessionService:
    from app.main import session_service
    return session_service

# ---------- DTOs ----------
class Normalization(BaseModel):
    neutralText: str = Field(..., description="Texto normalizado sem acentos")
    tokens: list[str]
    lengthWords: int
    lengthLetters: int
    lettersByToken: list[list[str]]


class StartSessionRequest(BaseModel):
    langage: Language = Field(..., description="pt-br ou en-us", alias="language")
    type: SessionType
    normalization: Normalization

    class Config:
        allow_population_by_field_name = True


# ---------- Endpoints ----------

@router.get("/health")
def health(language: Language = Query(Language.PT_BR, description="Linguagem do modelo a verificar"),
           service: VisionService = Depends(get_vision_service)):
    """
    Verifica se o detector daquela linguagem está rodando.
    """
    return {
        "status": "ok",
        "language": language.value,
        "running": service.is_running(language)
    }


@router.post("/start")
def start_capture(
    language: Language,
    camera_index: int = Query(..., description="Índice da câmera"),
    target_fps: int = Query(30, ge=5, le=60),
    width: Optional[int] = Query(None, ge=320, le=1920),
    height: Optional[int] = Query(None, ge=240, le=1080),
    service: VisionService = Depends(get_vision_service),
):
    """
    Inicia a captura da câmera para a linguagem informada (pt-br ou en-us).
    """
    try:
        service.start_capture(
            language=language,
            camera_index=camera_index,
            target_fps=target_fps,
            width=width,
            height=height,
        )
        return {
            "status": "started",
            "language": language.value,
            "camera_index": camera_index,
            "fps": target_fps,
            "width": width,
            "height": height,
        }
    except ModelNotConfiguredError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/stop")
def stop_capture(
    language: Language,
    service: VisionService = Depends(get_vision_service),
):
    """
    Para a captura para uma linguagem específica.
    """
    service.stop_capture(language)
    return {"status": "stopped", "language": language.value}


@router.get("/prediction")
def prediction(
    language: Language,
    service: VisionService = Depends(get_vision_service),
):
    """
    Retorna a última predição para a linguagem solicitada.
    """
    try:
        pred = service.get_latest_prediction(language)
    except DetectorNotRunningError as e:
        raise HTTPException(status_code=409, detail=str(e))

    if pred is None:
        return {"status": "no_prediction_yet", "language": language.value}

    msg = f'Foi identificado "{pred["label"]}" com confiança {pred["confidence"]*100:.1f}%'
    return {
        "status": "ok",
        "language": language.value,
        "prediction": pred,
        "message": msg,
    }


@router.get("/stream")
def stream_mjpeg(
    language: Language,
    quality: int = Query(85, ge=50, le=95),
    service: VisionService = Depends(get_vision_service),
):
    """
    Stream MJPEG do vídeo anotado da linguagem selecionada.
    """
    boundary = "frame"

    try:
        # faz uma checagem rápida
        if not service.is_running(language):
            raise DetectorNotRunningError("Detector não está rodando, chame /start primeiro.")
    except DetectorNotRunningError as e:
        raise HTTPException(status_code=409, detail=str(e))

    def gen():
        from time import sleep
        while service.is_running(language):
            try:
                jpeg = service.get_latest_jpeg(language, quality=quality)
            except DetectorNotRunningError:
                break

            if jpeg is None:
                sleep(0.01)
                continue

            yield (
                b"--" + boundary.encode() + b"\r\n"
                b"Content-Type: image/jpeg\r\n"
                b"Content-Length: " + str(len(jpeg)).encode() + b"\r\n\r\n" +
                jpeg + b"\r\n"
            )

        yield b"--" + boundary.encode() + b"--\r\n"

    return StreamingResponse(gen(), media_type=f"multipart/x-mixed-replace; boundary={boundary}")


@router.post("/session/start")
def start_session(
    payload: StartSessionRequest,
    session_service: SessionService = Depends(get_session_service),
):
    """
    Cria uma sessão de aprendizado baseada no body de normalização:
    - language (pt-br / en-us)
    - type (text / word)
    - normalization (tokens, lettersByToken, etc.)
    """
    session = session_service.start_session(
        language=payload.langage,
        session_type=payload.type,
        tokens=payload.normalization.tokens,
        letters_by_token=payload.normalization.lettersByToken,
    )

    return {
        "status": "session_created",
        "language": session.language.value,
        "type": session.type.value,
        "tokens": session.tokens,
        "message": "Sessão criada com sucesso. Use /vision/session/progress para acompanhar.",
    }

@router.get("/session/progress")
def session_progress(
    language: Language,
    session_service: SessionService = Depends(get_session_service),
):
    """
    Atualiza a sessão com base na última predição do modelo
    e retorna o progresso atual (palavra/letra alvo, tempo, confiança, etc.).
    """
    progress = session_service.update_and_get_progress(language)
    return progress

@router.post("/session/stop")
def stop_session(
    language: Language,
    session_service: SessionService = Depends(get_session_service),
):
    """
    Finaliza a sessão e retorna o resultado consolidado
    (reconhecidos + summary).
    """
    final = session_service.stop_session(language)
    return final
