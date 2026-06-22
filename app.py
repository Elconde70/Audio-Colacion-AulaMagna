"""Punto de entrada del reproductor manual de Colación Aula Magna."""

import sys

from src.ui.main_window import AudioColacionApp


def main() -> None:
    app = AudioColacionApp()
    if "--smoke-test" in sys.argv:
        app.after(500, app.destroy)
    app.mainloop()


if __name__ == "__main__":
    main()
