# app/model/session.py
from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Literal
import time

from app.common.enums import Language, SessionType


TEXT_CONF_THRESHOLD = 0.90
TEXT_HOLD_SECONDS = 1.0  # tempo mínimo para considerar um gesto de palavra estável

WORD_CONF_THRESHOLD = 0.90
WORD_HOLD_SECONDS = 2.0  # tempo mínimo para considerar uma letra estática estável

# Letras que naturalmente envolvem movimento
DYNAMIC_LETTERS = set(["h", "j", "k", "w", "x", "y", "z"])


@dataclass
class RecognitionSession:
    language: Language
    type: SessionType
    tokens: List[str]
    letters_by_token: List[List[str]]

    # estado geral
    status: Literal["in_progress", "completed"] = "in_progress"
    created_at: float = field(default_factory=time.time)

    # modo text (palavras)
    current_word_index: int = 0
    word_hold_start: Optional[float] = None
    word_conf_buffer: List[float] = field(default_factory=list)
    recognized_words: Dict[str, Dict] = field(default_factory=dict)

    # modo word (soletração)
    letters_sequence: List[str] = field(default_factory=list)
    current_letter_index: int = 0
    letter_hold_start: Optional[float] = None
    letter_conf_buffer: List[float] = field(default_factory=list)
    recognized_letters: List[Dict] = field(default_factory=list)

    # última predição observada
    last_prediction: Optional[Dict] = None

    def __post_init__(self):
        if self.type == SessionType.TEXT:
            # Nada especial além de garantir que existam tokens
            if not self.tokens:
                self.status = "completed"
        elif self.type == SessionType.WORD:
            # Flatten das letras em uma sequência única
            flat = []
            for group in self.letters_by_token:
                flat.extend(group)
            self.letters_sequence = flat
            if not self.letters_sequence:
                self.status = "completed"

    # ------------- Atualização da sessão com uma nova predição -------------

    def update_with_prediction(self, pred: Optional[Dict]) -> None:
        """Atualiza o estado da sessão com base na última predição do modelo."""
        if self.status == "completed":
            self.last_prediction = pred
            return

        if pred is None:
            # Sem predição = nada para atualizar, apenas registramos
            self.last_prediction = None
            return

        self.last_prediction = pred
        label = str(pred.get("label", "")).lower()
        conf = float(pred.get("confidence", 0.0))
        ts = float(pred.get("timestamp", time.time()))

        if self.type == SessionType.TEXT:
            self._update_text_mode(label, conf, ts)
        elif self.type == SessionType.WORD:
            self._update_word_mode(label, conf, ts)

    # ------------- Modo TEXT: palavras completas -------------

    def _update_text_mode(self, label: str, conf: float, ts: float) -> None:
        if self.current_word_index >= len(self.tokens):
            self.status = "completed"
            return

        target_word = self.tokens[self.current_word_index].lower()

        if label == target_word and conf >= TEXT_CONF_THRESHOLD:
            # Começa a contar tempo se ainda não começou
            if self.word_hold_start is None:
                self.word_hold_start = ts
                self.word_conf_buffer = [conf]
            else:
                self.word_conf_buffer.append(conf)

            duration = ts - self.word_hold_start
            avg_conf = sum(self.word_conf_buffer) / len(self.word_conf_buffer)

            if duration >= TEXT_HOLD_SECONDS and avg_conf >= TEXT_CONF_THRESHOLD:
                # Palavra concluída
                self.recognized_words[target_word] = {
                    "word": target_word,
                    "totalTime": duration,
                    "avgConfidence": avg_conf,
                    "framesCount": len(self.word_conf_buffer),
                }
                # Próxima palavra
                self.current_word_index += 1
                self.word_hold_start = None
                self.word_conf_buffer = []

                if self.current_word_index >= len(self.tokens):
                    self.status = "completed"
        else:
            # Predição diferente da palavra alvo => reset da contagem
            self.word_hold_start = None
            self.word_conf_buffer = []

    # ------------- Modo WORD: soletração -------------

    def _update_word_mode(self, label: str, conf: float, ts: float) -> None:
        if self.current_letter_index >= len(self.letters_sequence):
            self.status = "completed"
            return

        target_letter = self.letters_sequence[self.current_letter_index].lower()
        is_dynamic = target_letter in DYNAMIC_LETTERS

        if label == target_letter and conf >= WORD_CONF_THRESHOLD:
            if self.letter_hold_start is None:
                self.letter_hold_start = ts
                self.letter_conf_buffer = [conf]
            else:
                self.letter_conf_buffer.append(conf)

            duration = ts - self.letter_hold_start
            avg_conf = sum(self.letter_conf_buffer) / len(self.letter_conf_buffer)

            if duration >= WORD_HOLD_SECONDS and avg_conf >= WORD_CONF_THRESHOLD:
                # Letra concluída
                self.recognized_letters.append(
                    {
                        "letter": target_letter,
                        "globalIndex": self.current_letter_index,
                        "totalTime": duration,
                        "avgConfidence": avg_conf,
                        "framesCount": len(self.letter_conf_buffer),
                    }
                )
                self.current_letter_index += 1
                self.letter_hold_start = None
                self.letter_conf_buffer = []

                if self.current_letter_index >= len(self.letters_sequence):
                    self.status = "completed"

        else:
            # Se não é uma letra dinâmica, reset na mudança
            # Para letras dinâmicas (H,J,K,W,X,Y,Z) não zeramos o tempo,
            # permitindo movimentos com pequenas variações de predição.
            if not is_dynamic:
                self.letter_hold_start = None
                self.letter_conf_buffer = []

    # ------------- Representações para resposta -------------

    def build_progress_payload(self) -> Dict:
        """Retorna um snapshot do progresso atual da sessão."""
        base = {
            "language": self.language.value,
            "type": self.type.value,
            "status": self.status,
            "createdAt": self.created_at,
            "lastPrediction": self.last_prediction,
        }

        if self.type == SessionType.TEXT:
            current_word = (
                self.tokens[self.current_word_index]
                if self.current_word_index < len(self.tokens)
                else None
            )
            hold_time = 0.0
            avg_conf = 0.0
            if self.word_hold_start is not None and self.word_conf_buffer:
                now = time.time()
                hold_time = now - self.word_hold_start
                avg_conf = sum(self.word_conf_buffer) / len(self.word_conf_buffer)

            base.update(
                {
                    "mode": "text",
                    "currentWord": current_word,
                    "currentWordIndex": self.current_word_index,
                    "totalWords": len(self.tokens),
                    "completedWords": list(self.recognized_words.keys()),
                    "currentHoldTime": hold_time,
                    "currentAvgConfidence": avg_conf,
                }
            )
        else:
            current_letter = (
                self.letters_sequence[self.current_letter_index]
                if self.current_letter_index < len(self.letters_sequence)
                else None
            )
            hold_time = 0.0
            avg_conf = 0.0
            if self.letter_hold_start is not None and self.letter_conf_buffer:
                now = time.time()
                hold_time = now - self.letter_hold_start
                avg_conf = sum(self.letter_conf_buffer) / len(self.letter_conf_buffer)

            base.update(
                {
                    "mode": "word",
                    "currentLetter": current_letter,
                    "currentLetterIndex": self.current_letter_index,
                    "totalLetters": len(self.letters_sequence),
                    "completedLettersCount": len(self.recognized_letters),
                    "currentHoldTime": hold_time,
                    "currentAvgConfidence": avg_conf,
                }
            )

        return base

    def build_final_result(self) -> Dict:
        """Resultado final consolidado (para o /session/stop)."""

        # -----------------------------------------
        # MODO TEXT – PALAVRAS COMPLETAS
        # -----------------------------------------
        if self.type == SessionType.TEXT:
            total_time = sum(w["totalTime"] for w in self.recognized_words.values())

            avg_conf = (
                sum(w["avgConfidence"] for w in self.recognized_words.values())
                / len(self.recognized_words)
                if self.recognized_words else 0.0
            )

            return {
                "status": self.status,
                "language": self.language.value,
                "type": self.type.value,
                "tokens": self.tokens,
                "recognized": self.recognized_words,
                "summary": {
                    "totalWords": len(self.tokens),
                    "completedWords": len(self.recognized_words),
                    "totalTime": total_time,
                    "avgConfidence": avg_conf,
                },
            }

        # -----------------------------------------
        # MODO WORD – SOLETRAÇÃO
        # -----------------------------------------

        recognized_by_word: Dict[str, Dict] = {}

        # Segurança: garantir consistência
        num_tokens = len(self.tokens)
        num_letter_groups = len(self.letters_by_token)

        # Se houver menos grupos de letras que tokens → completar com listas vazias
        if num_letter_groups < num_tokens:
            missing = num_tokens - num_letter_groups
            self.letters_by_token.extend([[] for _ in range(missing)])

        # Se houver mais → cortar excedente
        if len(self.letters_by_token) > num_tokens:
            self.letters_by_token = self.letters_by_token[:num_tokens]

        flat_idx = 0
        for word_idx, word in enumerate(self.tokens):
            letters = self.letters_by_token[word_idx]
            n = len(letters)

            # segurança: se n ultrapassar o número de letras reconhecidas
            end_idx = min(flat_idx + n, len(self.recognized_letters))
            subset = self.recognized_letters[flat_idx:end_idx]

            flat_idx += n

            letters_list = [s["letter"] for s in subset]

            total_time = sum(s["totalTime"] for s in subset)
            avg_conf = (
                sum(s["avgConfidence"] for s in subset) / len(subset)
                if subset else 0.0
            )

            recognized_by_word[word] = {
                "letters": letters_list,
                "lettersMetrics": subset,
                "totalTime": total_time,
                "avgConfidence": avg_conf,
            }

        total_letters = len(self.letters_sequence)
        total_time_all = sum(s["totalTime"] for s in self.recognized_letters)
        avg_conf_all = (
            sum(s["avgConfidence"] for s in self.recognized_letters)
            / len(self.recognized_letters)
            if self.recognized_letters else 0.0
        )

        return {
            "status": self.status,
            "language": self.language.value,
            "type": self.type.value,
            "tokens": self.tokens,
            "recognized": recognized_by_word,
            "summary": {
                "totalLetters": total_letters,
                "completedLetters": len(self.recognized_letters),
                "totalTime": total_time_all,
                "avgConfidence": avg_conf_all,
            },
        }

