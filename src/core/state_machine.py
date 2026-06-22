"""Estados explícitos para las filas y el panel operativo."""

from enum import Enum


class SongState(str, Enum):
    SIN_ARCHIVO = "SIN ARCHIVO"
    PREPARADA = "PREPARADA"
    REPRODUCIENDO = "REPRODUCIENDO"
    DETENIDA = "DETENIDA"
    ERROR = "ERROR"


class SystemState(str, Enum):
    LISTO = "LISTO"
    REPRODUCIENDO = "REPRODUCIENDO"
    EMERGENCIA = "EMERGENCIA"
