from app.entity.text_entity import TextResponse, NormalizationResponse
from app.core.llm_client import LLMClient
from app.service.normalization_service import NormalizationService

class TextService:
    def __init__(self):
        self.llm = LLMClient()
        self.normalizer = NormalizationService()

    def process_message(self, type: str, language: str, message: str) -> TextResponse:
        interpreted_text = self.llm.extract_phrase(message, language)

        normalized = self.normalizer.normalize_text(interpreted_text)

        return TextResponse(
            language=language,
            type=type,
            normalization=NormalizationResponse(**normalized)
        )

