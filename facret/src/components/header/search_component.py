# =============================
# components/header/search_component.py
# =============================
"""
Buscador del header: busca páginas del menú (igual que el buscador del menú lateral,
con `config.menu_config.search_menu`) y muestra los resultados en una lista flotante
debajo de la caja. Clic en un resultado, o Enter, abre la página.
"""
import threading
from typing import Callable, Optional

import flet as ft

from components.panel import action_row, search_box
from config.menu_config import search_menu
from config.theme import AppTheme as T

_RESULTS_WIDTH = 420
_HIDE_DELAY = 0.2   # al perder el foco se espera un poco: si no, el clic en un resultado no llega


class SearchComponent:
    def __init__(
        self,
        page: ft.Page,
        placeholder: str = "Buscar en FACRET…",
        on_select: Optional[Callable[[str], None]] = None,
        anchor_left: float = 0,
        anchor_top: float = 0,
        height: int = 34,
    ):
        """`on_select(key)` abre la página elegida. `anchor_left`/`anchor_top` son la
        posición en la ventana donde empieza la lista de resultados (bajo la caja)."""
        self.page = page
        self.on_select = on_select
        self._box, self.search_field = search_box(placeholder, self._on_change, filled=True, height=height)
        self.search_field.on_submit = self._on_submit
        self.search_field.on_blur = lambda e: self._hide_later()
        self._matches: list = []
        self._results = ft.Column(spacing=0, tight=True)
        self._card = ft.Container(
            content=self._results,
            **T.get_panel_style(),
            padding=ft.padding.symmetric(vertical=T.SPACE_XS),
            shadow=ft.BoxShadow(blur_radius=8, color=ft.Colors.with_opacity(0.12, T.ON_SURFACE)),
            width=_RESULTS_WIDTH,
            left=anchor_left,
            top=anchor_top,
            visible=False,
        )

    def build(self):
        if self._card not in self.page.overlay:   # la vista se reconstruye al cambiar el tema
            self.page.overlay.append(self._card)
        return ft.Container(
            content=self._box,
            expand=True,
            padding=ft.padding.symmetric(horizontal=T.SPACE_L),
        )

    # ── Búsqueda ──────────────────────────────────────────────────────────

    def _on_change(self, e):
        self.show_results(e.control.value or "")

    def show_results(self, query: str):
        self._matches = search_menu(query)
        if not query.strip():
            self._card.visible = False
        else:
            self._results.controls = [
                action_row(item.icon, item.label, lambda e, k=item.key: self._select(k),
                           detail=f"en {parent.label}" if parent else None)
                for item, parent in self._matches
            ] or [ft.Container(
                content=ft.Text("Ninguna página coincide", size=T.TEXT_SMALL, color=T.ON_SURFACE_VARIANT),
                padding=ft.padding.symmetric(horizontal=T.SPACE_L, vertical=T.SPACE_S),
            )]
            self._card.visible = True
        self._refresh()

    def _on_submit(self, e):
        if self._matches:
            self._select(self._matches[0][0].key)   # Enter abre el primer resultado

    def _select(self, key: str):
        self.search_field.value = ""
        self._matches = []
        self._card.visible = False
        self._refresh()
        if self.on_select:
            self.on_select(key)

    def _hide_later(self):
        def hide():
            if self._card.visible:
                self._card.visible = False
                self._refresh()
        timer = threading.Timer(_HIDE_DELAY, hide)
        timer.daemon = True
        timer.start()

    def _refresh(self):
        try:
            self.page.update()
        except Exception:
            pass   # la página se está cerrando o reconstruyendo
