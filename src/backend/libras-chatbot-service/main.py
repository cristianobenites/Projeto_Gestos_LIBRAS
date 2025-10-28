from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.controller import text_controller

app = FastAPI(title="Text & Audio Interpreter API", version="1.2.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(text_controller.router)

@app.get("/")
def root():
    return {"status": "running", "message": "Interpreter API ready"}
