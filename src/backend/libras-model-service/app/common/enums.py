# app/common/enums.py
from enum import Enum


class Language(str, Enum):
    PT_BR = "pt-br"
    EN_US = "en-us"


class SessionType(str, Enum):
    TEXT = "text"
    LETTER = "letter"
