from pydantic import BaseModel
from typing import List
from typing import List, Literal

class TextRequest(BaseModel):
    type: Literal["text", "word"]     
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

