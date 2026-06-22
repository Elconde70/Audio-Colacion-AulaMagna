# Kit reutilizable UTN Haedo para apps web

Este kit deja una base visual institucional reutilizable para futuras apps Python/Flask/Waitress, paneles internos o prototipos web de UTN Facultad Regional Haedo.

La paleta sale de la pagina "Colores / Nuestros colores" del manual de uso de Logo UTN Haedo 2023.

## Contenido

```text
utn_haedo_app_theme/
├─ static/
│  ├─ css/
│  │  └─ utn_haedo_theme.css
│  ├─ img/
│  │  └─ README.md
│  └─ js/
│     └─ theme.js
├─ templates/
│  └─ base.html
└─ theme/
   ├─ __init__.py
   └─ utn_haedo.py
```

## Instalacion rapida en Flask

1. Copiar `static/css/utn_haedo_theme.css` a la carpeta `static/css` de la app.
2. Copiar `static/js/theme.js` a la carpeta `static/js` de la app.
3. Copiar `templates/base.html` a la carpeta `templates` de la app.
4. Copiar `theme/utn_haedo.py` si la app necesita colores desde Python.
5. Copiar el logo institucional full color a `static/img/logo-utn-haedo.webp`, `svg` o `png`.

En una plantilla Flask:

```html
{% extends "base.html" %}
{% block title %}Mi modulo{% endblock %}
{% block content %}
  <section class="utn-page-head">
    <div>
      <p class="utn-eyebrow">Modulo institucional</p>
      <h1>Panel operativo</h1>
      <p>Descripcion breve del uso real del sistema.</p>
    </div>
    <a class="btn-utn" href="#">Accion principal</a>
  </section>

  <section class="utn-grid utn-grid-3">
    <article class="card-utn">
      <span class="utn-kpi">12</span>
      <strong>Reservas hoy</strong>
    </article>
  </section>
{% endblock %}
```

## Colores institucionales

| Uso sugerido | HEX | RGB |
| --- | --- | --- |
| Azul petroleo institucional | `#00455C` | `0, 69, 92` |
| Celeste | `#00D2F2` | `0, 210, 242` |
| Verde | `#8DCC3D` | `141, 204, 61` |
| Amarillo | `#FFAB00` | `255, 171, 0` |
| Rojo / fucsia | `#FF2644` | `255, 38, 68` |
| Violeta | `#B047B3` | `176, 71, 179` |

## Reglas de uso de logo

- Usar el logo full color siempre que el fondo tenga contraste suficiente.
- En fondos oscuros o cargados, usar una version blanca del logo.
- Evitar recortar o reconstruir el logo desde capturas del PDF.
- Usar la alternativa informal solo para piezas de comunicacion orientadas a alumnado, no para documentos oficiales.
- Mantener el logo como elemento grafico central de marca en login, encabezado o portada.

## Accesibilidad

- Usar `--utn-azul` con texto blanco para botones principales y encabezados.
- Evitar texto blanco sobre `--utn-celeste`, `--utn-verde` o `--utn-amarillo`; usar azul petroleo o textos oscuros.
- Reservar `--utn-rojo` para errores o alertas criticas.
- Usar foco visible en botones, enlaces e inputs.

## Archivos clave

- `static/css/utn_haedo_theme.css`: tema visual completo con variables, layout, botones, tarjetas, alertas, tablas y formularios.
- `templates/base.html`: plantilla Flask/Jinja base con header institucional.
- `theme/utn_haedo.py`: constantes y helper para exponer la paleta desde Python.
- `static/js/theme.js`: inicializacion minima para anio del footer y marca de carga del tema.
