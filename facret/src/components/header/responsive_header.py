# =============================
# components/header/responsive_header.py
# =============================
import flet as ft

from components.header.app_brand import BRAND_WIDTH, AppBrandComponent
from components.header.search_component import SearchComponent
from components.panel import icon_button
from config.theme import AppTheme as T
from logic.logger import get_logger
from .tools_component import ToolsComponent, ToolButton

logger = get_logger(__name__)

HEADER_HEIGHT = 52
SEARCH_HEIGHT = 34


class ResponsiveDriveHeader:
    """Barra superior: marca, buscador y herramientas.
    Estilo desde AppTheme y components/panel.py; sin colores ni medidas escritos aquí.

    Ayuda y la cuenta (Perfil, Cerrar sesión) están escondidas hasta que tengan una
    función real; `components/header/user_session.py` queda listo para volver a usarse.
    """

    def __init__(self, page: ft.Page):
        self.page = page
        self.mobile_breakpoint = 768
        self.is_mobile = self._check_if_mobile()
        # Callback de navegación — se asigna desde gui.py después de construir el layout
        self.on_navigate = None

        self.tools_config = [
            ToolButton("gear", "Configuración", self._handle_settings_click, mobile_priority=2),
            # Sin número hasta que haya avisos reales (badge_count=...)
            ToolButton("bell", "Notificaciones", self._handle_notifications_click, mobile_priority=1),
        ]
        self._init_components()
        self.page.on_resize = self._on_page_resize

    def _check_if_mobile(self):
        return (self.page.width or 1200) < self.mobile_breakpoint

    def _init_components(self):
        self.app_brand = AppBrandComponent(compact_mode=self.is_mobile)
        # La lista de resultados empieza justo bajo la caja de búsqueda:
        # margen del header + marca + margen del buscador
        left = T.SPACE_L + (0 if self.is_mobile else BRAND_WIDTH) + T.SPACE_L
        top = (HEADER_HEIGHT + SEARCH_HEIGHT) / 2 + T.SPACE_XS
        self.search_component = SearchComponent(page=self.page, on_select=self._handle_search_select,
                                                anchor_left=left, anchor_top=top, height=SEARCH_HEIGHT)
        self.tools_component = ToolsComponent(tools=self.tools_config, mobile_mode=self.is_mobile)

    def build(self):
        leading = [icon_button("menu", "Menú", None)] if self.is_mobile else []
        return ft.Container(
            content=ft.Row(
                [
                    *leading,
                    self.app_brand.build(),
                    self.search_component.build(),
                    self.tools_component.build(),
                ],
                spacing=0,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            height=HEADER_HEIGHT,
            padding=ft.padding.symmetric(horizontal=T.SPACE_L),
            bgcolor=T.SURFACE,
            border=ft.border.only(bottom=ft.BorderSide(1, T.OUTLINE)),
        )

    def _on_page_resize(self, e):
        old_mobile_state = self.is_mobile
        self.is_mobile = self._check_if_mobile()
        if old_mobile_state != self.is_mobile:
            self._init_components()

    # Event handlers
    def _handle_search_select(self, key: str):
        if self.on_navigate:
            self.on_navigate(key)

    def _handle_settings_click(self, e):
        if self.on_navigate:
            self.on_navigate("settings")

    def _handle_notifications_click(self, e):
        logger.debug("Notificaciones pulsadas (sin implementar)")
