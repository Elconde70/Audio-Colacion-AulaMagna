"""Normalización predecible para texto reconocido y frases trigger."""

from __future__ import annotations

import re
import unicodedata


def normalize_text(value: str) -> str:
    """Minúsculas, sin tildes/puntuación y con un único espacio entre palabras."""
    decomposed = unicodedata.normalize("NFKD", value.casefold())
    without_accents = "".join(character for character in decomposed if not unicodedata.combining(character))
    without_punctuation = re.sub(r"[\W_]+", " ", without_accents, flags=re.UNICODE)
    return " ".join(without_punctuation.split())
