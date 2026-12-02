# =============================
# components/header/app_brand.py
# =============================
import flet as ft

from components.icon import icon
from components.panel import fui_title
from config.theme import AppTheme as T


BRAND_WIDTH = 180   # ancho fijo en escritorio: el header lo usa para ubicar la lista del buscador


class AppBrandComponent:
    """Marca de la app: ícono + nombre en letra condensada (estilo "Expediente")."""

    def __init__(self, app_name: str = "FACRET", icon_name: str = "folder-library", compact_mode: bool = False):
        self.app_name = app_name
        self.icon_name = icon_name
        self.compact_mode = compact_mode

    def build(self):
        return ft.Container(
            content=ft.Row(
                [
                    icon(self.icon_name, size=20, color=T.PRIMARY),
                    fui_title(self.app_name, size=22, color=T.PRIMARY),
                ],
                spacing=T.SPACE_S,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            padding=ft.padding.symmetric(horizontal=T.SPACE_S),
            width=None if self.compact_mode else BRAND_WIDTH,
        )
