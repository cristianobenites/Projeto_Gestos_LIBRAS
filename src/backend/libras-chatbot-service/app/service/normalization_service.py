import re
from typing import List

class NormalizationService:
    """
    Serviço responsável por normalizar o texto:
    - Remover acentos e pontuação
    - Quebrar em tokens
    - Soletrar cada palavra
    """
    def normalize_text(self, text: str):
        # Remove pontuação e normaliza espaços
        text = re.sub(r"[^\w\s]", "", text.lower()).strip()

        # Divide em tokens (palavras)
        tokens = text.split()

        # Quebra cada token em letras
        letters_by_token = [[char for char in token] for token in tokens]

        # Conta palavras e letras
        length_words = len(tokens)
        length_letters = sum(len(token) for token in tokens)

        return {
            "neutralText": text,
            "tokens": tokens,
            "lengthWords": length_words,
            "lengthLetters": length_letters,
            "lettersByToken": letters_by_token
        }
