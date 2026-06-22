"""Estados visuales de IA sin acoplarlos aún a un motor de reconocimiento."""

from enum import Enum


class AIStatus(str, Enum):
    DESHABILITADA = "IA DESHABILITADA"
    PREPARADA = "PREPARADA"
    ESPERANDO_TRIGGER = "ESPERANDO TRIGGER"
    TRIGGER_DETECTADO = "TRIGGER DETECTADO"
    EJECUTADA = "EJECUTADA"


def resolve_ai_status(
    system_enabled: bool,
    song_enabled: bool,
    valid_audio: bool,
    trigger: str,
    listening: bool,
) -> AIStatus:
    """Indica el único estado que puede mostrar una fila antes de implementar Vosk."""
    if not system_enabled or not song_enabled or not valid_audio or not trigger.strip():
        return AIStatus.DESHABILITADA
    return AIStatus.ESPERANDO_TRIGGER if listening else AIStatus.PREPARADA
