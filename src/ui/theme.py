"""Adaptación de la paleta oficial UTN Haedo para CustomTkinter."""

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

ROOT_DIR = Path(__file__).resolve().parents[2]
LOGO_PATH = ROOT_DIR / "utn_haedo_app_theme" / "static" / "img" / "logo-utn-haedo.webp"

FONT = "Segoe UI"
