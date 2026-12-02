# =============================
# components/header/app_brand.py
# =============================
import flet as ft

from components.panel import fui_title
from config.theme import AppTheme as T

BRAND_WIDTH = 180   # ancho fijo en escritorio: el header lo usa para ubicar la lista del buscador
LOGO = "/logo.png"  # la abejita de FACRET (src/assets/logo.png, recortada de favicon.png sin el texto)
LOGO_SIZE = 26


class AppBrandComponent:
    """Marca de la app: la abejita + el nombre en letra condensada (estilo "Expediente")."""

    def __init__(self, app_name: str = "FACRET", compact_mode: bool = False):
        self.app_name = app_name
        self.compact_mode = compact_mode

    def build(self):
        return ft.Container(
            content=ft.Row(
                [
                    ft.Image(src=LOGO, width=LOGO_SIZE, height=LOGO_SIZE, fit=ft.ImageFit.CONTAIN),
                    fui_title(self.app_name, size=22, color=T.PRIMARY),
                ],
                spacing=T.SPACE_S,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            padding=ft.padding.symmetric(horizontal=T.SPACE_XS),
            width=None if self.compact_mode else BRAND_WIDTH,
        )
