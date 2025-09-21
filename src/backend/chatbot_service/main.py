from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Literal
from uuid import uuid4
from datetime import datetime, timezone
import random

Role = Literal["user", "assistant", "system"]

class ChatSendRequest(BaseModel):
    text: str
    sessionId: str | None = None

class ChatMessage(BaseModel):
    id: str
    role: Role
    content: str
    createdAt: str

class ChatSendResponse(BaseModel):
    messages: List[ChatMessage]
    letters: List[str]          # 🔹 NOVO: letras da mensagem do usuário

def mk_msg(role: Role, content: str) -> ChatMessage:
    return ChatMessage(
        id=str(uuid4()),
        role=role,
        content=content,
        createdAt=datetime.now(timezone.utc).isoformat()
    )

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health():
    return {"ok": True}

STEP1 = [
    "OK, recebi sua mensagem. Vamos processar…",
    "Beleza! Peguei seu texto aqui, processando agora…",
    "Mensagem recebida! Preparando tudo por aqui…",
]
STEP2 = [
    "Pronto, agora vamos praticar!",
    "Tudo certo! Partiu praticar!",
    "Processo concluído. Bora treinar?",
]
STEP3 = [
    "Muito bom! Qual outra palavra você quer aprender?",
    "Excelente! Me diga outra palavra para treinarmos.",
    "Show! Qual próxima palavra vamos praticar?",
]

@app.post("/chat/send", response_model=ChatSendResponse)
def chat_send(req: ChatSendRequest):
    user_text = (req.text or "").strip()

    # 🔹 NOVO: quebra em letras (apenas caracteres alfabéticos, sem espaços)
    letters = [ch.lower() for ch in user_text if ch.isalpha()]

    if not user_text:
        return ChatSendResponse(
            messages=[mk_msg("assistant", "Envie algum texto 🙂")],
            letters=[]
        )

    msgs = [
        mk_msg("assistant", random.choice(STEP1)),
        mk_msg("assistant", random.choice(STEP2)),
        mk_msg("assistant", random.choice(STEP3)),
    ]
    return ChatSendResponse(messages=msgs, letters=letters)
