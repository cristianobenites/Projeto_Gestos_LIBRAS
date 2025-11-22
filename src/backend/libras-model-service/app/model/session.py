# app/model/session.py
from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import List, Dict, Optional
import time


# ---------------- ENUMS ----------------

class SessionStatus(str, Enum):
    IDLE = "idle"
    RUNNING = "running"
    COMPLETED = "completed"


class SessionType(str, Enum):
    TEXT = "text"
    LETTER = "letter"


class Language(str, Enum):
    PT_BR = "pt-br"
    EN_US = "en-us"


# ---------------- SESSION ----------------

@dataclass
class Session:
    language: Language
    type: SessionType
    tokens: List[str]
    letters_by_token: List[List[str]]

    status: SessionStatus = SessionStatus.RUNNING
    created_at: float = field(default_factory=time.time)

    letters_sequence: List[str] = field(default_factory=list)
    current_index: int = 0

    recognized_letters: List[Dict] = field(default_factory=list)
    recognized_words: Dict[str, Dict] = field(default_factory=dict)

    current_attempts: int = 0
    letter_start_ts: Optional[float] = None
    first_correct_ts: Optional[float] = None
    hold_start_ts: Optional[float] = None
    current_hold_time: float = 0.0

    confidence_accum: float = 0.0
    confidence_count: int = 0

    last_pred_label: Optional[str] = None
    last_pred_confidence: float = 0.0

    conf_threshold: float = 0.9
    required_hold_word: float = 2.0
    required_hold_text: float = 1.0

    def __post_init__(self):
        # 🔹 Normaliza tudo para minúsculo
        self.tokens = [t.lower() for t in self.tokens]
        self.letters_by_token = [
            [l.lower() for l in group] for group in self.letters_by_token
        ]

        if self.type == SessionType.LETTER:
            self.letters_sequence = [
                l for group in self.letters_by_token for l in group
            ]
        else:
            self.letters_sequence = []

        self.letter_start_ts = time.time()

    # ---------------------------------------------------------------------
    # PREDIÇÃO VINDO DO VisionService
    # ---------------------------------------------------------------------
    def handle_prediction(self, label: Optional[str], confidence: float, ts: Optional[float] = None):
        if self.status != SessionStatus.RUNNING:
            return

        # Se não tem mão → apenas reseta hold e espera
        if label is None:
            self._reset_hold_only()
            return

        # 🔹 Normaliza label para minúsculo
        label = label.lower()

        if ts is None:
            ts = time.time()

        self.last_pred_label = label
        self.last_pred_confidence = confidence

        if self.type == SessionType.LETTER:
            self._handle_word_prediction(label, confidence, ts)
        else:
            self._handle_text_prediction(label, confidence, ts)

    # ---------------------------------------------------------------------
    # WORD MODE — cada letra isolada
    # ---------------------------------------------------------------------
    def _handle_word_prediction(self, label: str, confidence: float, ts: float):
        if self.current_index >= len(self.letters_sequence):
            self.status = SessionStatus.COMPLETED
            return

        target = self.letters_sequence[self.current_index]

        # Pred errado
        if label.lower() != target.lower() or confidence < self.conf_threshold:
            if self.last_pred_label != label:
                self.current_attempts += 1
            self._reset_hold_only()
            return

        # Primeira vez que acertou
        if self.first_correct_ts is None:
            self.first_correct_ts = ts

        # Começou hold
        if self.hold_start_ts is None:
            self.hold_start_ts = ts
            self.current_hold_time = 0.0
            self.confidence_accum = 0.0
            self.confidence_count = 0

        # Atualiza hold
        self.current_hold_time = ts - self.hold_start_ts
        self.confidence_accum += confidence
        self.confidence_count += 1

        # Concluiu letra
        if self.current_hold_time >= self.required_hold_word:
            reaction_time = self.first_correct_ts - self.letter_start_ts
            avg_conf = self.confidence_accum / max(1, self.confidence_count)
            total_time = ts - self.letter_start_ts

            self.recognized_letters.append({
                "letter": target,
                "attempts": self.current_attempts,
                "reactionTime": reaction_time,
                "holdTime": self.current_hold_time,
                "totalTime": total_time,
                "avgConfidence": avg_conf,
            })

            # Avança letra
            self.current_index += 1
            self._reset_for_next_target(ts)

            if self.current_index >= len(self.letters_sequence):
                self.status = SessionStatus.COMPLETED

    # ---------------------------------------------------------------------
    # TEXT MODE — palavra inteira como gesto
    # ---------------------------------------------------------------------
    def _handle_text_prediction(self, label: str, confidence: float, ts: float):
        if self.current_index >= len(self.tokens):
            self.status = SessionStatus.COMPLETED
            return

        target_word = self.tokens[self.current_index]

        if label.lower() != target_word.lower() or confidence < self.conf_threshold:
            if self.last_pred_label != label:
                self.current_attempts += 1
            self._reset_hold_only()
            return

        if self.first_correct_ts is None:
            self.first_correct_ts = ts

        if self.hold_start_ts is None:
            self.hold_start_ts = ts
            self.current_hold_time = 0.0
            self.confidence_accum = 0.0
            self.confidence_count = 0

        self.current_hold_time = ts - self.hold_start_ts
        self.confidence_accum += confidence
        self.confidence_count += 1

        if self.current_hold_time >= self.required_hold_text:
            reaction_time = self.first_correct_ts - self.letter_start_ts
            avg_conf = self.confidence_accum / max(1, self.confidence_count)
            total_time = ts - self.letter_start_ts

            self.recognized_words[target_word] = {
                "letters": self.letters_by_token[self.current_index],
                "attempts": self.current_attempts,
                "reactionTime": reaction_time,
                "holdTime": self.current_hold_time,
                "totalTime": total_time,
                "avgConfidence": avg_conf,
            }

            self.current_index += 1
            self._reset_for_next_target(ts)

            if self.current_index >= len(self.tokens):
                self.status = SessionStatus.COMPLETED

    # ---------------------------------------------------------------------
    # HELPERS
    # ---------------------------------------------------------------------
    def _reset_hold_only(self):
        self.hold_start_ts = None
        self.current_hold_time = 0.0
        self.confidence_accum = 0.0
        self.confidence_count = 0

    def _reset_for_next_target(self, ts: float):
        self.current_attempts = 0
        self.letter_start_ts = ts
        self.first_correct_ts = None
        self.hold_start_ts = None
        self.current_hold_time = 0.0
        self.confidence_accum = 0.0
        self.confidence_count = 0

    # ---------------------------------------------------------------------
    # PROGRESS SNAPSHOT
    # ---------------------------------------------------------------------
    def build_progress(self) -> Dict:
        base = {
            "status": self.status.value,
            "language": self.language.value,
            "type": self.type.value,
            "lastPredictedLabel": self.last_pred_label,
            "lastPredictedConfidence": self.last_pred_confidence,
        }

        if self.type == SessionType.LETTER:
            current_letter = (
                self.letters_sequence[self.current_index]
                if self.current_index < len(self.letters_sequence)
                else None
            )

            label_norm = (self.last_pred_label or "").lower()
            target_norm = (current_letter or "").lower()

            is_correct = (
                label_norm == target_norm
                and self.last_pred_confidence >= self.conf_threshold
            )

            base.update({
                "currentLetter": current_letter,
                "currentIndex": self.current_index,
                "currentHoldTime": self.current_hold_time,
                "requiredHoldTime": self.required_hold_word,
                "isCorrect": is_correct,
                "attempts": self.current_attempts,
                "completedLettersCount": len(self.recognized_letters),
                "totalLetters": len(self.letters_sequence),
            })

        else:
            current_word = (
                self.tokens[self.current_index]
                if self.current_index < len(self.tokens)
                else None
            )

            label_norm = (self.last_pred_label or "").lower()
            target_norm = (current_word or "").lower()

            is_correct = (
                label_norm == target_norm
                and self.last_pred_confidence >= self.conf_threshold
            )

            base.update({
                "currentWord": current_word,
                "currentIndex": self.current_index,
                "currentHoldTime": self.current_hold_time,
                "requiredHoldTime": self.required_hold_text,
                "isCorrect": is_correct,
                "attempts": self.current_attempts,
                "completedWords": list(self.recognized_words.keys()),
                "totalWords": len(self.tokens),
            })

        return base

    # ---------------------------------------------------------------------
    # FINAL RESULT
    # ---------------------------------------------------------------------
    def build_final_result(self) -> Dict:
        if self.type == SessionType.TEXT:
            total_time = sum(w["totalTime"] for w in self.recognized_words.values())
            avg_conf = (
                sum(w["avgConfidence"] for w in self.recognized_words.values())
                / max(1, len(self.recognized_words))
            )

            return {
                "status": self.status.value,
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

        # WORD MODE RESULT
        recognized_by_word: Dict[str, Dict] = {}
        flat_idx = 0

        for word_idx, letter in enumerate(self.tokens):
            letters = self.letters_by_token[word_idx]
            n = len(letters)

            end_idx = min(flat_idx + n, len(self.recognized_letters))
            subset = self.recognized_letters[flat_idx:end_idx]
            flat_idx += n

            letters_list = [s["letter"] for s in subset]

            total_time = sum(s["totalTime"] for s in subset)
            avg_conf = (
                sum(s["avgConfidence"] for s in subset) / max(1, len(subset))
            )

            recognized_by_word[letter] = {
                "letters": letters_list,
                "lettersMetrics": subset,
                "totalTime": total_time,
                "avgConfidence": avg_conf,
            }

        total_letters = len(self.letters_sequence)
        total_time_all = sum(s["totalTime"] for s in self.recognized_letters)
        avg_conf_all = (
            sum(s["avgConfidence"] for s in self.recognized_letters)
            / max(1, len(self.recognized_letters))
        )

        return {
            "status": self.status.value,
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
