# app/controller/vision_controller.py
from __future__ import annotations

from typing import Literal, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from app.common.enums import Language, SessionType
from app.common.exceptions import DetectorNotRunningError, ModelNotConfiguredError
from app.service.vision_service import VisionService
from app.service.session_service import SessionService

router = APIRouter(prefix="/vision", tags=["vision"])


def get_vision_service() -> VisionService:
    from app.main import vision_service
    return vision_service

def get_session_service() -> SessionService:
    from app.main import session_service
    return session_service


# ---------------- DTOs ----------------

class Normalization(BaseModel):
    neutralText: str
    tokens: list[str]
    lengthWords: int
    lengthLetters: int
    lettersByToken: list[list[str]]


class StartSessionRequest(BaseModel):
    language: Language = Field(..., alias="language")
    type: SessionType
    normalization: Normalization

    class Config:
        allow_population_by_field_name = True


# ---------------- HEALTH ----------------

@router.get("/health")
def health(
    language: Language = Query(Language.PT_BR),
    service: VisionService = Depends(get_vision_service),
):
    return {
        "status": "ok",
        "language": language.value,
        "running": service.is_running(language),
    }


# ---------------- CAPTURA ----------------

@router.post("/start")
def start_capture(
    language: Language,
    camera_index: int = Query(...),
    target_fps: int = Query(30, ge=5, le=60),
    width: Optional[int] = Query(None, ge=320, le=1920),
    height: Optional[int] = Query(None, ge=240, le=1080),
    service: VisionService = Depends(get_vision_service),
):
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
    service.stop_capture(language)
    return {"status": "stopped", "language": language.value}


# ---------------- PREDIÇÃO ----------------

@router.get("/prediction")
def prediction(
    language: Language,
    service: VisionService = Depends(get_vision_service),
):
    try:
        pred = service.get_latest_prediction(language)
    except DetectorNotRunningError as e:
        raise HTTPException(status_code=409, detail=str(e))

    if pred is None:
        return {"status": "no_prediction_yet", "language": language.value}

    return {
        "status": "ok",
        "language": language.value,
        "prediction": pred,
        "message": f'Foi identificado "{pred["label"]}" com confiança {pred["confidence"]*100:.1f}%',
    }


# ---------------- STREAM MJPEG ----------------

@router.get("/stream")
def stream_mjpeg(
    language: Language,
    quality: int = Query(85, ge=50, le=95),
    service: VisionService = Depends(get_vision_service),
):
    boundary = "frame"

    if not service.is_running(language):
        raise HTTPException(status_code=409, detail="Detector não está rodando, chame /start primeiro.")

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

    return StreamingResponse(
        gen(),
        media_type=f"multipart/x-mixed-replace; boundary={boundary}"
    )


# ---------------- SESSÃO ----------------

@router.post("/session/start")
def start_session(
    payload: StartSessionRequest,
    session_service: SessionService = Depends(get_session_service),
):
    session = session_service.start_session(
        language=payload.language,
        session_type=payload.type,
        tokens=payload.normalization.tokens,
        letters_by_token=payload.normalization.lettersByToken,
    )

    return {
        "status": "session_created",
        "language": session.language.value,
        "type": session.type.value,
        "tokens": session.tokens,
        "message": "Sessão criada com sucesso. Use /vision/session/progress para acompanhar."
    }


@router.get("/session/progress")
def session_progress(
    language: Language,
    session_service: SessionService = Depends(get_session_service),
):
    progress = session_service.update_and_get_progress(language)
    return progress


@router.post("/session/stop")
def stop_session(
    language: Language,
    session_service: SessionService = Depends(get_session_service),
):
    final = session_service.stop_session(language)
    return final
