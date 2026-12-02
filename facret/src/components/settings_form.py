# =============================
# components/settings_form.py
# =============================
"""
Piezas visuales de la pantalla Configuración, genéricas para cualquier opción
de config/settings_schema.py:

- setting_row(): nombre y descripción a la izquierda, valor en el medio, botón a la derecha.
- settings_group(): panel de un grupo (Datos, Outlook…) con su título y sus filas.
"""
import flet as ft

from components.panel import group_separator, panel_title
from config.settings_schema import Setting
from config.theme import AppTheme as T

_LABEL_WIDTH = 240


def setting_label(setting: Setting) -> ft.Column:
    """Nombre de la opción y, debajo, su descripción en gris."""
    return ft.Column(
        [ft.Text(setting.label, size=T.TEXT, weight=ft.FontWeight.W_600, color=T.ON_SURFACE),
         ft.Text(setting.description, size=T.TEXT_SMALL, color=T.ON_SURFACE_VARIANT)],
        spacing=2,
        tight=True,
        width=_LABEL_WIDTH,
    )


def setting_row(setting: Setting, value: str, action: ft.Control | None = None,
                numeric: bool = True) -> ft.Container:
    """Fila de una opción. `numeric=True` muestra el valor en letra de ancho fijo (rutas, correos)."""
    value_text = ft.Text(
        value or "Sin definir", size=T.TEXT_SMALL + 1 if numeric else T.TEXT,
        color=T.ON_SURFACE if value else T.ON_SURFACE_VARIANT,
        font_family=T.FONT_NUMBERS if numeric and value else None,
        selectable=True, expand=True, max_lines=2, overflow=ft.TextOverflow.ELLIPSIS,
    )
    row = [setting_label(setting), value_text]
    if action:
        row.append(action)
    return ft.Container(
        content=ft.Row(row, spacing=T.SPACE_L, vertical_alignment=ft.CrossAxisAlignment.CENTER),
        padding=ft.padding.symmetric(horizontal=T.SPACE_M, vertical=T.SPACE_S),
    )


def settings_group(title: str, icon_name: str, rows: list[ft.Control]) -> ft.Container:
    """Panel de un grupo de opciones, con una línea fina entre filas."""
    body: list[ft.Control] = [panel_title(icon_name, title)]
    for n, row in enumerate(rows):
        if n:
            body.append(group_separator())
        body.append(row)
    return ft.Container(
        content=ft.Column(body, spacing=0, tight=True),
        **T.get_panel_style(),
    )
