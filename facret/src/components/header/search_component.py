# =============================
# components/header/search_component.py
# =============================
"""
Buscador del header: muestra en una lista flotante, bajo la caja, las entradas que
coinciden con lo escrito. Clic en una entrada, o Enter, la abre.

Qué se puede buscar lo decide quien lo usa con `entries(query)`: el header combina
las páginas del menú (config.menu_config.search_menu, igual que el menú lateral)
con acciones como "Configuración" o "Acerca de FACRET" (ver responsive_header.py).

Cerrar la lista: como un menú desplegable, detrás de ella hay una capa invisible que
cubre la ventana; un clic fuera la cierra. (No se cierra al perder el foco la caja:
eso ocurre al presionar el botón, y si el clic duraba un poco, la lista desaparecía
antes de soltarlo y el clic en el resultado se perdía.)
"""
from dataclasses import dataclass
from typing import Callable, Optional

import flet as ft

from components.panel import action_row, search_box
from config.theme import AppTheme as T

_RESULTS_WIDTH = 420
_MAX_RESULTS = 8


@dataclass(frozen=True)
class SearchEntry:
    """Una entrada que el buscador puede encontrar y abrir."""
    label: str
    icon: str                            # nombre en components/icon.py
    on_select: Callable[[], None]
    detail: str | None = None            # texto gris al lado ("en Configuración")
    keywords: str = ""                   # palabras extra donde también se busca

    def matches(self, query: str) -> bool:
        return query in f"{self.label} {self.keywords}".lower()


class SearchComponent:
    def __init__(
        self,
        page: ft.Page,
        entries: Callable[[str], list[SearchEntry]],
        placeholder: str = "Buscar en FACRET…",
        anchor_left: float = 0,
        anchor_top: float = 0,
        height: int = 34,
    ):
        """`entries(query)` devuelve las entradas que coinciden. `anchor_left`/`anchor_top`
        son la posición en la ventana donde empieza la lista (bajo la caja)."""
        self.page = page
        self.entries = entries
        self._box, self.search_field = search_box(placeholder, self._on_change, filled=True, height=height)
        self.search_field.on_submit = self._on_submit
        self._matches: list[SearchEntry] = []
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
        # Capa invisible detrás de la lista: un clic fuera de la lista la cierra
        self._barrier = ft.Container(left=0, top=0, right=0, bottom=0, bgcolor=ft.Colors.TRANSPARENT,
                                     on_click=lambda e: self.close(), visible=False)

    def build(self):
        for layer in (self._barrier, self._card):         # la capa primero, la lista encima
            if layer not in self.page.overlay:            # la vista se reconstruye al cambiar el tema
                self.page.overlay.append(layer)
        return ft.Container(
            content=self._box,
            expand=True,
            padding=ft.padding.symmetric(horizontal=T.SPACE_L),
        )

    # ── Búsqueda ──────────────────────────────────────────────────────────

    def _on_change(self, e):
        self.show_results(e.control.value or "")

    def show_results(self, query: str):
        query = query.strip().lower()
        if not query:
            self.close()
            return
        self._matches = self.entries(query)[:_MAX_RESULTS]
        self._results.controls = [
            action_row(entry.icon, entry.label, lambda e, en=entry: self._select(en), detail=entry.detail)
            for entry in self._matches
        ] or [ft.Container(
            content=ft.Text("No hay coincidencias", size=T.TEXT_SMALL, color=T.ON_SURFACE_VARIANT),
            padding=ft.padding.symmetric(horizontal=T.SPACE_L, vertical=T.SPACE_S),
        )]
        self._card.visible = self._barrier.visible = True
        self._refresh()

    def _on_submit(self, e):
        if self._matches:
            self._select(self._matches[0])   # Enter abre la primera entrada

    def _select(self, entry: SearchEntry):
        self.search_field.value = ""
        self.close()
        entry.on_select()

    def close(self):
        self._matches = []
        self._card.visible = self._barrier.visible = False
        self._refresh()

    def _refresh(self):
        try:
            self.page.update()
        except Exception:
            pass   # la página se está cerrando o reconstruyendo
