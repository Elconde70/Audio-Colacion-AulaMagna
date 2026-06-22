"""Adaptación de la paleta oficial UTN Haedo para CustomTkinter."""

import sys
from pathlib import Path

from utn_haedo_app_theme.theme.utn_haedo import UTN_HAEDO_THEME


def color(name: str) -> str:
    """Obtiene colores desde la fuente institucional, nunca desde componentes."""
    return str(UTN_HAEDO_THEME[name]["hex"])


AZUL = color("azul")
AZUL_HOVER = "#00384A"
CELESTE = color("celeste")
VERDE = color("verde")
AMARILLO = color("amarillo")
ROJO = color("rojo")
ROJO_HOVER = "#D91635"
VIOLETA = color("violeta")
BACKGROUND = color("background")
TEXT = color("text")
BORDER = color("border")

# Tonos claros derivados de los colores declarados por el kit institucional.
SURFACE = "#FFFFFF"
SURFACE_SOFT = "#FAFCFC"
CELESTE_SOFT = "#DFF8FC"
VERDE_SOFT = "#EDF8DF"
AMARILLO_SOFT = "#FFF3D6"
ROJO_SOFT = "#FFE4E8"
VIOLETA_SOFT = "#F6E5F7"
MUTED = "#526A73"
DISABLED = "#E7EEF1"

def _resource_root() -> Path:
    """Ruta de recursos de desarrollo o de PyInstaller onedir."""
    if getattr(sys, "frozen", False):
        return Path(getattr(sys, "_MEIPASS", Path(sys.executable).resolve().parent))
    return Path(__file__).resolve().parents[2]


RESOURCE_ROOT = _resource_root()
# En onedir se escribe junto al ejecutable; los recursos permanecen en _internal.
DATA_ROOT = Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else RESOURCE_ROOT
LOGO_PATH = RESOURCE_ROOT / "utn_haedo_app_theme" / "static" / "img" / "logo-utn-haedo.webp"
MODEL_ROOT = RESOURCE_ROOT / "models"

FONT = "Segoe UI"
