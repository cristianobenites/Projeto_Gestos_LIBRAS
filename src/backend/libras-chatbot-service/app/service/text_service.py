from app.entity.text_entity import TextResponse, NormalizationResponse
from app.core.llm_client import LLMClient
from app.service.normalization_service import NormalizationService

class TextService:
    def __init__(self):
        self.llm = LLMClient()
        self.normalizer = NormalizationService()

    def process_message(self, type: str, langage: str, message: str) -> TextResponse:
        # 1️⃣ Interpreta a frase com a LLM
        interpreted_text = self.llm.extract_phrase(message, langage)

        # 2️⃣ Normaliza o texto e quebra em tokens/letras
        normalized = self.normalizer.normalize_text(interpreted_text)

        # 3️⃣ Retorna o formato final
        return TextResponse(
            normalization=NormalizationResponse(**normalized)
        )
