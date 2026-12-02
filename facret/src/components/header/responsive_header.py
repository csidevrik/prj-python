# =============================
# components/header/responsive_header.py
# =============================
import flet as ft

from components.header.app_brand import AppBrandComponent
from components.header.search_component import SearchComponent
from components.header.user_session import UserSessionComponent
from components.panel import icon_button
from config.theme import AppTheme as T
from logic.logger import get_logger
from .tools_component import ToolsComponent, ToolButton

logger = get_logger(__name__)


class ResponsiveDriveHeader:
    """Barra superior: marca, buscador, herramientas y cuenta.
    Estilo desde AppTheme y components/panel.py; sin colores ni medidas escritos aquí."""

    def __init__(self, page: ft.Page):
        self.page = page
        self.mobile_breakpoint = 768
        self.is_mobile = self._check_if_mobile()
        # Callback de navegación — se asigna desde gui.py después de construir el layout
        self.on_navigate = None

        self.tools_config = [
            ToolButton("question", "Ayuda", self._handle_help_click, mobile_priority=2),
            ToolButton("gear", "Configuración", self._handle_settings_click, mobile_priority=2),
            ToolButton("bell", "Notificaciones", self._handle_notifications_click,
                       badge_count=3, mobile_priority=1),
        ]
        self._init_components()
        self.page.on_resize = self._on_page_resize

    def _check_if_mobile(self):
        return (self.page.width or 1200) < self.mobile_breakpoint

    def _init_components(self):
        self.app_brand = AppBrandComponent(compact_mode=self.is_mobile)
        self.search_component = SearchComponent(page=self.page, on_search=self._handle_search,
                                                mobile_mode=self.is_mobile)
        self.tools_component = ToolsComponent(tools=self.tools_config, mobile_mode=self.is_mobile)
        self.user_session = UserSessionComponent(
            user_name="Usuario",
            on_profile_click=self._handle_profile_click,
            on_logout_click=self._handle_logout_click,
        )

    def build(self):
        leading = [icon_button("menu", "Menú", None)] if self.is_mobile else []
        return ft.Container(
            content=ft.Row(
                [
                    *leading,
                    self.app_brand.build(),
                    self.search_component.build(),
                    self.tools_component.build(),
                    ft.Container(content=self.user_session.build(), padding=ft.padding.only(left=T.SPACE_S)),
                ],
                spacing=0,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            height=52,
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
    def _handle_search(self, query: str):
        logger.debug("Búsqueda del encabezado (sin implementar): %s", query)

    def _handle_help_click(self, e):
        logger.debug("Ayuda pulsada (sin implementar)")

    def _handle_settings_click(self, e):
        if self.on_navigate:
            self.on_navigate("settings")

    def _handle_notifications_click(self, e):
        logger.debug("Notificaciones pulsadas (sin implementar)")

    def _handle_profile_click(self):
        logger.debug("Perfil pulsado (sin implementar)")

    def _handle_logout_click(self):
        logger.debug("Cerrar sesión pulsado (sin implementar)")
