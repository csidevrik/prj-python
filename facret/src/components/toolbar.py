# =============================
# components/toolbar.py
# =============================
import flet as ft

from components.icon import icon
from components.panel import fui_label, icon_button
from config.menu_config import ALL_ITEMS
from config.theme import AppTheme as T

LABEL_MAP = {item.key: item.label for item in ALL_ITEMS}


class DriveToolbarComponent:
    """Barra de ruta: botón del menú lateral y "FACRET › PÁGINA ACTUAL"."""

    def __init__(self, page: ft.Page, on_toggle_sidebar):
        self.page = page
        self._on_toggle_sidebar = on_toggle_sidebar
        self._breadcrumb_text = fui_label(LABEL_MAP.get("home", "Página principal"), color=T.ON_SURFACE)

    def build(self):
        return ft.Container(
            content=ft.Row(
                [
                    icon_button("menu", "Mostrar u ocultar el menú", self._on_toggle_sidebar),
                    fui_label("FACRET"),
                    icon("chevron-right", size=12, color=T.ON_SURFACE_VARIANT),
                    self._breadcrumb_text,
                ],
                spacing=T.SPACE_S,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            height=36,
            padding=ft.padding.symmetric(horizontal=T.SPACE_S),
            bgcolor=T.SURFACE,
            border=ft.border.only(bottom=ft.BorderSide(1, T.OUTLINE)),
        )

    def update_breadcrumb(self, key: str):
        self._breadcrumb_text.value = LABEL_MAP.get(key, key).upper()
        self._breadcrumb_text.update()
