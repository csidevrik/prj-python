# =============================
# components/settings_panel.py
# =============================
"""
Panel de configuración de FACRET.
Sección principal: selector visual de paleta de colores.

Cómo funciona el cambio de paleta:
  - Las paletas están en config/theme.py (PALETTES); aquí solo se muestran.
  - Al elegir una: AppTheme.apply_palette(name), se guarda en la
    configuración ("paleta") y se reconstruye la vista con los colores nuevos.
  - gui.py aplica la paleta guardada al arrancar.
"""
import flet as ft
from components.icon import icon
from components.panel import (group_separator, key_value_row, page_header, panel_title,
                              single_column_page, text_button)
from config.theme import DEFAULT_PALETTE, PALETTES, AppTheme as T
from logic.config_manager import load_config, save_config
from logic.logger import get_logger
from version import __version__

logger = get_logger(__name__)

_CARD_WIDTH = 200


class SettingsPanel:
    def __init__(self, page: ft.Page):
        self.page = page

    # ── Build ─────────────────────────────────────────────────────────────

    def build(self) -> ft.Control:
        return single_column_page(
            page_header("gear", "Configuración", "Apariencia y datos de FACRET"),
            ft.Column([self._build_theme_section(), self._build_about_section()],
                      spacing=T.SPACE_M, tight=True),
        )

    # ── Paletas ───────────────────────────────────────────────────────────

    def _build_theme_section(self):
        reset = text_button("refresh", "Restablecer predeterminada",
                            lambda e: self._apply_palette(DEFAULT_PALETTE),
                            tooltip=f"Volver a la paleta {DEFAULT_PALETTE}")
        return ft.Container(
            content=ft.Column(
                [
                    panel_title("symbol-color", "Paleta de colores", reset),
                    ft.Container(
                        content=ft.Column(
                            [
                                ft.Text("Elige el tema visual de la aplicación. El color primario "
                                        "afecta botones, íconos activos y selecciones.",
                                        size=T.TEXT_SMALL, color=T.ON_SURFACE_VARIANT),
                                # Tarjetas de paleta (se acomodan solas al ancho disponible)
                                ft.Row([self._build_theme_card(p) for p in PALETTES],
                                       wrap=True, spacing=T.SPACE_M, run_spacing=T.SPACE_M),
                            ],
                            spacing=T.SPACE_M,
                            tight=True,
                        ),
                        padding=T.SPACE_M,
                    ),
                ],
                spacing=0,
                tight=True,
            ),
            **T.get_panel_style(),
        )

    def _build_theme_card(self, theme: dict) -> ft.Container:
        is_active = theme["name"] == T.ACTIVE_PALETTE
        # Franja con los colores de la paleta: primario (ancho), contenedor, fondo y texto
        swatches = ft.Row(
            [
                ft.Container(bgcolor=theme["primary"], expand=2),
                ft.Container(bgcolor=theme["primary_container"], expand=1),
                ft.Container(bgcolor=theme["surface_variant"], expand=1),
                ft.Container(bgcolor=theme["on_surface"], expand=1),
            ],
            spacing=0,
        )
        style = T.get_panel_style()
        if is_active:
            # Activa: barra tomate a la izquierda, como lo elegido en el resto de la app
            line = ft.BorderSide(1, T.OUTLINE)
            style["border"] = ft.Border(left=ft.BorderSide(4, T.ACCENT), top=line, right=line, bottom=line)

        return ft.Container(
            content=ft.Column(
                [
                    ft.Container(content=swatches, height=36, border_radius=T.RADIUS,
                                 clip_behavior=ft.ClipBehavior.HARD_EDGE,
                                 border=ft.border.all(1, T.OUTLINE)),
                    ft.Row(
                        [
                            ft.Column(
                                [
                                    ft.Text(theme["name"], size=T.TEXT, weight=ft.FontWeight.W_600,
                                            color=T.ON_SURFACE),
                                    ft.Text(theme["desc"], size=T.TEXT_SMALL, color=T.ON_SURFACE_VARIANT),
                                ],
                                spacing=0,
                                tight=True,
                                expand=True,
                            ),
                            icon("check", size=16, color=T.ACCENT) if is_active else ft.Container(),
                        ],
                        vertical_alignment=ft.CrossAxisAlignment.START,
                    ),
                ],
                spacing=T.SPACE_S,
                tight=True,
            ),
            **style,
            width=_CARD_WIDTH,
            padding=T.SPACE_S,
            on_click=lambda e, name=theme["name"]: self._apply_palette(name),
            tooltip=None if is_active else f"Usar la paleta {theme['name']}",
        )

    # ── Acerca de ─────────────────────────────────────────────────────────

    def _build_about_section(self):
        rows = [
            key_value_row("Versión", __version__, numeric=True, label_width=140),
            key_value_row("Motor UI", "Flet (Flutter)", label_width=140),
            key_value_row("Fuente de facturas", "Outlook local (COM)", label_width=140),
            key_value_row("Paleta activa", T.ACTIVE_PALETTE, label_width=140),
        ]
        body = []
        for n, row in enumerate(rows):
            if n:
                body.append(group_separator())
            body.append(ft.Container(content=row, padding=ft.padding.symmetric(vertical=T.SPACE_XS)))
        return ft.Container(
            content=ft.Column(
                [
                    panel_title("info", "Acerca de FACRET"),
                    ft.Container(content=ft.Column(body, spacing=0, tight=True),
                                 padding=ft.padding.symmetric(horizontal=T.SPACE_M, vertical=T.SPACE_S)),
                ],
                spacing=0,
                tight=True,
            ),
            **T.get_panel_style(),
        )

    # ── Apply palette ─────────────────────────────────────────────────────

    def _apply_palette(self, name: str):
        # 1. El tema cambia TODOS sus colores (la lógica vive en config/theme.py)
        name = T.apply_palette(name)

        # 2. Guardarla para el próximo arranque, conservando el resto de la configuración
        config = load_config()
        config["paleta"] = name
        save_config(config)
        logger.info("Paleta de colores: %s", name)

        # 3. Esquema Material de Flet y reconstruir toda la UI con los colores nuevos
        self.page.theme = T.get_theme()
        on_rebuild = (self.page.data or {}).get("on_theme_change")
        if on_rebuild:
            on_rebuild()
