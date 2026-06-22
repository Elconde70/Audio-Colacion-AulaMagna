"""Genera iconos PNG deterministas para el Stream Deck con la paleta UTN Haedo."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


SIZE = 144
OUT_DIR = Path(__file__).resolve().parents[1] / "assets" / "stream_deck"
COLORS = {
    "azul": "#00455C", "celeste_soft": "#DFF8FC", "verde": "#8DCC3D",
    "verde_soft": "#EDF8DF", "amarillo": "#FFAB00", "amarillo_soft": "#FFF3D6",
    "violeta": "#B047B3", "violeta_soft": "#F6E5F7", "rojo": "#FF2644",
}


def font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for candidate in ("C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/arialbd.ttf"):
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default()


def create_icon(filename: str, title: str, subtitle: str, background: str, foreground: str) -> None:
    image = Image.new("RGB", (SIZE, SIZE), background)
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((8, 8, SIZE - 8, SIZE - 8), radius=18, outline=foreground, width=4)
    title_font = font(42 if len(title) <= 3 else 25)
    subtitle_font = font(18)
    title_box = draw.textbbox((0, 0), title, font=title_font)
    subtitle_box = draw.textbbox((0, 0), subtitle, font=subtitle_font)
    draw.text(((SIZE - (title_box[2] - title_box[0])) / 2, 42), title, font=title_font, fill=foreground)
    draw.text(((SIZE - (subtitle_box[2] - subtitle_box[0])) / 2, 96), subtitle, font=subtitle_font, fill=foreground)
    image.save(OUT_DIR / filename, "PNG")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for number in range(1, 11):
        create_icon(f"cancion_{number:02d}.png", str(number), "CANCIÓN", COLORS["celeste_soft"], COLORS["azul"])
    create_icon("stop_general.png", "STOP", "GENERAL", COLORS["violeta_soft"], COLORS["azul"])
    create_icon("activar_ia.png", "IA", "ACTIVA", COLORS["verde_soft"], COLORS["azul"])
    create_icon("modo_manual.png", "MODO", "MANUAL", COLORS["amarillo_soft"], COLORS["azul"])
    create_icon("restablecer.png", "RESET", "SISTEMA", COLORS["violeta_soft"], COLORS["violeta"])
    create_icon("emergencia.png", "SOS", "EMERGENCIA", COLORS["rojo"], "#FFFFFF")


if __name__ == "__main__":
    main()
