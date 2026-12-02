# =============================
# pages/home_page.py
# =============================
"""
Página principal: resumen de la última descarga y accesos a cada paso del trabajo.

Los datos salen de la configuración (`ultima_descarga`, que guarda Download FACS);
no hay cifras inventadas: si todavía no hubo descargas, lo dice.
"""
import flet as ft

from components.panel import (action_row, fui_label, page_header, panel_title,
                              single_column_page, stat_tile, text_button)
from config.menu_config import ALL_ITEMS
from config.theme import AppTheme as T
from logic.config_manager import load_config

# Accesos de la principal, en el orden del trabajo: (clave del menú, para qué sirve).
# El ícono y el nombre salen de config/menu_config.py.
SHORTCUTS = [
    ("my_drive",     "Descarga los XML y PDF de ETAPA desde Outlook"),
    ("gestion_facs", "Revisa, limpia, renombra y procesa los archivos"),
    ("contracts",    "Servicios contratados con ETAPA y sus valores"),
]


class HomePage:
    def __init__(self, page: ft.Page):
        self.page = page

    def build(self) -> ft.Control:
        return single_column_page(
            page_header("home", "Página principal", "Resumen de FACRET",
                        extra=text_button("cloud-download", "Ir a Download FACS",
                                          lambda e: self._navigate("my_drive"))),
            ft.Column([self._build_last_download(), self._build_shortcuts()],
                      spacing=T.SPACE_L, tight=True),
        )

    # ── Última descarga ───────────────────────────────────────────────────

    def _build_last_download(self) -> ft.Control:
        last = load_config().get("ultima_descarga") or {}
        if not last:
            return ft.Column(
                [fui_label("Última descarga"),
                 ft.Text("Todavía no hay descargas registradas.", size=T.TEXT, color=T.ON_SURFACE_VARIANT)],
                spacing=T.SPACE_XS, tight=True,
            )
        return ft.Column(
            [
                ft.Row(
                    [fui_label("Última descarga"),
                     ft.Text(last.get("fecha", "—"), size=T.TEXT_SMALL, color=T.ON_SURFACE_VARIANT,
                             font_family=T.FONT_NUMBERS)],
                    spacing=T.SPACE_S, vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                ft.Row(
                    [
                        stat_tile("Correos revisados", str(last.get("correos", 0))),
                        stat_tile("Archivos descargados", str(last.get("descargados", 0))),
                        stat_tile("Ya existían (saltados)", str(last.get("saltados", 0))),
                    ],
                    spacing=T.SPACE_M,
                ),
            ],
            spacing=T.SPACE_XS,
            tight=True,
        )

    # ── Accesos ───────────────────────────────────────────────────────────

    def _build_shortcuts(self) -> ft.Control:
        items = {item.key: item for item in ALL_ITEMS}
        rows = [
            action_row(items[key].icon, items[key].label, lambda e, k=key: self._navigate(k),
                       detail=detail, trailing="chevron-right")
            for key, detail in SHORTCUTS if key in items
        ]
        return ft.Container(
            content=ft.Column([panel_title("play-circle", "Flujo de trabajo"), *rows],
                              spacing=0, tight=True),
            **T.get_panel_style(),
            padding=ft.padding.only(bottom=T.SPACE_XS),
        )

    # ── Navegación ────────────────────────────────────────────────────────

    def _navigate(self, key: str):
        on_nav = (self.page.data or {}).get("on_navigate")
        if on_nav:
            on_nav(key)
