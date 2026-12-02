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
from components.panel import text_button
from config.theme import DEFAULT_PALETTE, PALETTES, AppTheme as T
from logic.config_manager import load_config, save_config
from logic.logger import get_logger

logger = get_logger(__name__)


class SettingsPanel:
    def __init__(self, page: ft.Page):
        self.page = page
        self._status_text = ft.Text("", size=12, color=T.SUCCESS)

    # ── Build ─────────────────────────────────────────────────────────────

    def build(self) -> ft.Control:
        return ft.Container(
            content=ft.Column(
                [
                    self._build_header(),
                    ft.Divider(height=1, color=T.OUTLINE),
                    ft.Container(
                        content=ft.Column(
                            [
                                self._build_theme_section(),
                                ft.Container(height=24),
                                self._build_about_section(),
                            ],
                            spacing=0,
                            scroll=ft.ScrollMode.AUTO,
                        ),
                        expand=True,
                        padding=ft.padding.symmetric(horizontal=32, vertical=20),
                    ),
                ],
                spacing=0,
                expand=True,
            ),
            expand=True,
            bgcolor=T.SURFACE_VARIANT,
        )

    # ── Header ────────────────────────────────────────────────────────────

    def _build_header(self):
        return ft.Container(
            content=ft.Row(
                [
                    ft.Container(
                        content=ft.Icon(
                            ft.Icons.SETTINGS_OUTLINED,
                            size=24,
                            color=T.PRIMARY,
                        ),
                        bgcolor=ft.Colors.with_opacity(0.1, T.PRIMARY),
                        border_radius=10,
                        padding=10,
                    ),
                    ft.Column(
                        [
                            ft.Text(
                                "Configuración",
                                size=18,
                                weight=ft.FontWeight.W_600,
                                color=T.ON_SURFACE,
                            ),
                            ft.Text(
                                "Personaliza la apariencia de FACRET",
                                size=12,
                                color=T.ON_SURFACE_VARIANT,
                            ),
                        ],
                        spacing=2,
                        tight=True,
                    ),
                ],
                spacing=14,
            ),
            padding=ft.padding.symmetric(horizontal=24, vertical=16),
            bgcolor=T.SURFACE,
        )

    # ── Theme section ──────────────────────────────────────────────────────

    def _build_theme_section(self):
        return ft.Container(
            content=ft.Column(
                [
                    ft.Row(
                        [
                            ft.Icon(
                                ft.Icons.PALETTE_OUTLINED,
                                size=16,
                                color=T.ON_SURFACE_VARIANT,
                            ),
                            ft.Text(
                                "Paleta de colores",
                                size=14,
                                weight=ft.FontWeight.W_600,
                                color=T.ON_SURFACE,
                                expand=True,
                            ),
                            text_button("refresh", "Restablecer predeterminada",
                                        lambda e: self._apply_palette(DEFAULT_PALETTE),
                                        tooltip=f"Volver a la paleta {DEFAULT_PALETTE}"),
                        ],
                        spacing=8,
                    ),
                    ft.Text(
                        "Elige el tema visual de la aplicación. "
                        "El color primario afecta botones, íconos activos y selecciones.",
                        size=12,
                        color=T.ON_SURFACE_VARIANT,
                    ),
                    ft.Container(height=12),
                    # Tarjetas de paleta (se acomodan solas al ancho disponible)
                    ft.Row(
                        controls=[self._build_theme_card(p) for p in PALETTES],
                        wrap=True,
                        spacing=12,
                        run_spacing=12,
                    ),
                    ft.Container(height=8),
                    self._status_text,
                ],
                spacing=6,
            ),
            **T.get_card_style(),
            padding=20,
        )

    def _build_theme_card(self, theme: dict) -> ft.Container:
        is_active = theme["name"] == T.ACTIVE_PALETTE
        primary   = theme["primary"]
        container = theme["primary_container"]

        swatches = ft.Row(
            [
                # Swatch PRIMARY (grande)
                ft.Container(
                    bgcolor=primary,
                    border_radius=ft.border_radius.only(top_left=8, bottom_left=8),
                    expand=2,
                ),
                # Swatch PRIMARY_CONTAINER
                ft.Container(bgcolor=container, expand=1),
                # Swatch fondo de página de la paleta
                ft.Container(bgcolor=theme["surface_variant"], expand=1),
                # Swatch ON_SURFACE
                ft.Container(
                    bgcolor=theme["on_surface"],
                    border_radius=ft.border_radius.only(top_right=8, bottom_right=8),
                    expand=1,
                ),
            ],
            spacing=0,
            expand=True,
        )

        return ft.Container(
            content=ft.Column(
                [
                    # Franja de colores
                    ft.Container(
                        content=swatches,
                        height=52,
                        border_radius=8,
                        clip_behavior=ft.ClipBehavior.HARD_EDGE,
                        border=ft.border.all(
                            2,
                            primary if is_active else T.OUTLINE,
                        ),
                    ),
                    ft.Container(height=8),
                    ft.Row(
                        [
                            ft.Column(
                                [
                                    ft.Text(
                                        theme["name"],
                                        size=13,
                                        weight=ft.FontWeight.W_500,
                                        color=T.ON_SURFACE,
                                    ),
                                    ft.Text(
                                        theme["desc"],
                                        size=11,
                                        color=T.ON_SURFACE_VARIANT,
                                    ),
                                ],
                                spacing=1,
                                tight=True,
                                expand=True,
                            ),
                            # Indicador de activo
                            ft.Container(
                                content=ft.Icon(
                                    ft.Icons.CHECK_CIRCLE,
                                    size=16,
                                    color=primary,
                                ),
                                visible=is_active,
                            ),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.START,
                    ),
                ],
                spacing=0,
            ),
            **T.get_card_style(),
            width=200,
            padding=12,
            on_click=lambda e, name=theme["name"]: self._apply_palette(name),
            tooltip=None if is_active else f"Usar la paleta {theme['name']}",
            # Activa: barra tomate a la izquierda, como lo elegido en el resto de la app
            border=ft.border.only(left=ft.BorderSide(4, T.ACCENT)) if is_active else None,
        )

    # ── About section ─────────────────────────────────────────────────────

    def _build_about_section(self):
        return ft.Container(
            content=ft.Column(
                [
                    ft.Row(
                        [
                            ft.Icon(
                                ft.Icons.INFO_OUTLINE,
                                size=16,
                                color=T.ON_SURFACE_VARIANT,
                            ),
                            ft.Text(
                                "Acerca de FACRET",
                                size=14,
                                weight=ft.FontWeight.W_600,
                                color=T.ON_SURFACE,
                            ),
                        ],
                        spacing=8,
                    ),
                    ft.Container(height=8),
                    ft.Row(
                        [
                            ft.Text("Versión", size=13, color=T.ON_SURFACE_VARIANT, expand=True),
                            ft.Text("1.0.0", size=13, color=T.ON_SURFACE),
                        ]
                    ),
                    ft.Divider(height=1, color=T.OUTLINE),
                    ft.Row(
                        [
                            ft.Text("Motor UI", size=13, color=T.ON_SURFACE_VARIANT, expand=True),
                            ft.Text("Flet (Flutter)", size=13, color=T.ON_SURFACE),
                        ]
                    ),
                    ft.Divider(height=1, color=T.OUTLINE),
                    ft.Row(
                        [
                            ft.Text("Fuente de facturas", size=13, color=T.ON_SURFACE_VARIANT, expand=True),
                            ft.Text("Outlook local (COM)", size=13, color=T.ON_SURFACE),
                        ]
                    ),
                ],
                spacing=6,
            ),
            **T.get_card_style(),
            padding=20,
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
