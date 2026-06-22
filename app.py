"""Punto de entrada del reproductor manual de Colación Aula Magna."""

from src.ui.main_window import AudioColacionApp


def main() -> None:
    app = AudioColacionApp()
    app.mainloop()


if __name__ == "__main__":
    main()
