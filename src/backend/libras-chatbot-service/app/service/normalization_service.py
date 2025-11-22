import re
from typing import List

class NormalizationService:

    def normalize_text(self, text: str):
        text = re.sub(r"[^\w\s]", "", text.lower()).strip()

        tokens = text.split()

        letters_by_token = [[char for char in token] for token in tokens]

        length_words = len(tokens)
        length_letters = sum(len(token) for token in tokens)

        return {
            "neutralText": text,
            "tokens": tokens,
            "lengthWords": length_words,
            "lengthLetters": length_letters,
            "lettersByToken": letters_by_token
        }
