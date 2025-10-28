from pydantic import BaseModel
from typing import List

class TextRequest(BaseModel):
    type: str     # "text" | "audio" | "letters" (mantive livre p/ futuro)
    langage: str  # "pt-br" | "en-us"
    message: str

class NormalizationResponse(BaseModel):
    neutralText: str
    tokens: List[str]
    lengthWords: int
    lengthLetters: int
    lettersByToken: List[List[str]]

class TextResponse(BaseModel):
    status: str = "ok"
    statusCode: int = 200
    langage: str
    type: str
    normalization: NormalizationResponse

