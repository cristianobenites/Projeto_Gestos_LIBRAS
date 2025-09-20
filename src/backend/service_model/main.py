# backend/service_model/main.py
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import StreamingResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from model.model_vision import RealtimeHandDetector
import time

app = FastAPI(title="Libras Hand Detection API", version="4.0.0")

# CORS livre para dev (restrinja em prod)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

detector = RealtimeHandDetector(
    weights_dir="model/weights",
    model_name="modelo_libras_lstm.h5",
    label_encoder_name="label_encoder_libras.pkl",
    sequence_len=15,
    target_fps=30,
    jpeg_quality=85,
)

@app.get("/health")
def health():
    return {"status": "ok", "running": detector.is_running()}

@app.get("/cameras")
def cameras(max_index: int = Query(8, ge=1, le=50)):
    return {"cameras": detector.list_cameras(max_index=max_index)}

@app.post("/start_detect")
def start_detect(
    camera_index: int = Query(0, description="Índice da câmera"),
    target_fps: int = Query(30, ge=5, le=60, description="FPS desejado"),
    width: int | None = Query(None, description="Largura (opcional)"),
    height: int | None = Query(None, description="Altura (opcional)"),
):
    try:
        detector.start(
            camera_index=camera_index,
            width=width,
            height=height,
            target_fps=target_fps,
        )
        return {"status": "started", "camera_index": camera_index, "fps": target_fps, "width": width, "height": height}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/stop")
def stop():
    detector.stop()
    return {"status": "stopped"}

@app.get("/stream")
def stream_mjpeg(quality: int = Query(85, ge=50, le=95)):
    if not detector.is_running():
        raise HTTPException(status_code=409, detail="Detect não está rodando. Chame POST /start_detect primeiro.")

    boundary = "frame"

    def gen():
        while detector.is_running():
            jpeg = detector.get_latest_jpeg(quality=quality)
            if jpeg is None:
                time.sleep(0.01)
                continue
            yield (
                b"--" + boundary.encode() + b"\r\n"
                b"Content-Type: image/jpeg\r\n"
                b"Content-Length: " + str(len(jpeg)).encode() + b"\r\n\r\n" +
                jpeg + b"\r\n"
            )
        yield b"--" + boundary.encode() + b"--\r\n"

    return StreamingResponse(gen(), media_type=f"multipart/x-mixed-replace; boundary={boundary}")

@app.get("/prediction")
def prediction():
    pred = detector.get_latest_prediction()
    if pred is None:
        return {"status": "no_prediction_yet"}
    # mensagem amigável
    msg = f'Foi identificado a letra "{pred["label"]}" com confiança {pred["confidence"]*100:.1f}%'
    return {"status": "ok", "prediction": pred, "message": msg}

@app.get("/")
def root():
    return JSONResponse({
        "message": "Libras Hand Detection API",
        "endpoints": {
            "health": "GET /health",
            "cameras": "GET /cameras?max_index=8",
            "start_detect": "POST /start_detect?camera_index=1&target_fps=30&width=1280&height=720",
            "stream": "GET /stream",
            "prediction": "GET /prediction",
            "stop": "POST /stop"
        }
    })
