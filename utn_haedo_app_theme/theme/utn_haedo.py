UTN_HAEDO_THEME = {
    "azul": {"hex": "#00455C", "rgb": (0, 69, 92), "usage": "Encabezados, botones principales, texto sobre fondos claros."},
    "celeste": {"hex": "#00D2F2", "rgb": (0, 210, 242), "usage": "Bordes activos, foco, acentos y bandas institucionales."},
    "verde": {"hex": "#8DCC3D", "rgb": (141, 204, 61), "usage": "Estados correctos, confirmaciones y disponibilidad."},
    "amarillo": {"hex": "#FFAB00", "rgb": (255, 171, 0), "usage": "Advertencias, pendientes y bloqueos no criticos."},
    "rojo": {"hex": "#FF2644", "rgb": (255, 38, 68), "usage": "Errores, cancelaciones y alertas criticas."},
    "violeta": {"hex": "#B047B3", "rgb": (176, 71, 179), "usage": "Acento secundario, etiquetas y elementos destacados."},
    "background": {"hex": "#F5F7F8", "rgb": (245, 247, 248), "usage": "Fondo general de app."},
    "text": {"hex": "#1F2933", "rgb": (31, 41, 51), "usage": "Texto principal."},
    "border": {"hex": "#D9E2E7", "rgb": (217, 226, 231), "usage": "Bordes, divisores y tablas."},
}


def css_variables(prefix="utn"):
    return {
        f"--{prefix}-{name}": value["hex"]
        for name, value in UTN_HAEDO_THEME.items()
    }
