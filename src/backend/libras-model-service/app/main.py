# app/main.py
from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.controller.vision_controller import router as vision_router
from app.service.vision_service import VisionService
from app.service.session_service import SessionService

app = FastAPI(
    title="Libras / Sign Vision API",
    version="1.0.0",
    description="API de Visão Computacional multi-linguagem (pt-br / en-us) usando FastAPI e arquitetura hexagonal.",
)

# CORS para desenvolvimento
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# "Singleton" de serviço de visão (injetado via Depends)
vision_service = VisionService()
session_service = SessionService(vision_service=vision_service)

# Rotas
app.include_router(vision_router)


@app.get("/")
def root():
    return {
        "message": "Libras / Sign Vision API",
        "endpoints": {
            "health": "GET /vision/health?language=pt-br",
            "start_capture": "POST /vision/start?language=pt-br",
            "stop_capture": "POST /vision/stop?language=pt-br",
            "stream": "GET /vision/stream?language=pt-br",
            "prediction": "GET /vision/prediction?language=pt-br",
            "start_session": "POST /vision/session/start",
        },
    }
