from fastapi import APIRouter, Form, File, UploadFile, HTTPException
from app.entity.text_entity import TextRequest
from app.service.text_service import TextService
from app.service.transcription_service import TranscriptionService

router = APIRouter(prefix="/api/v1/interpreter", tags=["Interpreter Service"])

text_service = TextService()
transcription_service = TranscriptionService()

# ------------- JSON (application/json) -------------
@router.post("", summary="Interpret message (JSON)")
async def interpret_text_json(payload: TextRequest):
    """
    Recebe JSON:
    {
      "type": "text",
      "langage": "pt-br",
      "message": "eu quero aprender a frase eu gosto de voce"
    }
    """
    try:
        return text_service.process_message(
            type=payload.type,
            langage=payload.langage,
            message=payload.message
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ------------- UPLOAD (multipart/form-data) -------------
@router.post("/upload", summary="Receive audio (multipart/form-data)")
async def interpret_text_upload(
    type: str = Form(...),        # use "audio" aqui
    langage: str = Form(...),
    message: str = Form(None),    # opcional
    file: UploadFile = File(None) # arquivo de áudio
):
    """
    Recebe multipart/form-data:
      - type: audio
      - langage: pt-br|en-us
      - file: <seu_arquivo.mp3>
      - message: (opcional)
    Por enquanto só armazena e devolve placeholder de transcrição.
    """
    try:
        if type == "audio" and file:
            file_path = f"./temp_{file.filename}"
            with open(file_path, "wb") as f:
                f.write(await file.read())

            # placeholder p/ futura transcrição
            message = TranscriptionService().transcribe_audio(file_path)

        return text_service.process_message(type=type, langage=langage, message=message or "")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
