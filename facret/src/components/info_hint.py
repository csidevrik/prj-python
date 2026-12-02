# =============================
# components/info_hint.py
# =============================
"""
Ficha de información al costado de una fila ("InfoHint").

El tooltip de Flet solo aparece arriba o abajo y, con textos largos, tapa las
filas vecinas de una lista. Esta ficha aparece a la DERECHA de la fila, a su
misma altura (o a la izquierda si no cabe en la ventana), con fondo blanco algo
opaco y letra del color de la paleta, suavizado.

Uso (una sola ficha por página, compartida por todas las filas):
    hint = InfoHint.for_page(page)
    widgets.append(hint.attach(row, "Descripción larga…", anchor_width=290))

`anchor_width` es el ancho aproximado de la fila: la ficha se ubica a la derecha
de ese ancho. Usa los colores de AppTheme vigentes al mostrarse, así que sigue
la paleta activa sin hacer nada.
"""
import threading

import flet as ft

from config.theme import AppTheme as T

_DELAY = 0.5     # segundos quieto sobre la fila antes de mostrarse
_WIDTH = 300     # ancho máximo de la ficha; el texto baja de línea
_GAP = 8         # separación entre la fila y la ficha


class InfoHint:
    _PAGE_KEY = "info_hint"

    @classmethod
    def for_page(cls, page: ft.Page) -> "InfoHint":
        """La ficha compartida de la página (se crea la primera vez)."""
        if page.data is None:
            page.data = {}
        hint = page.data.get(cls._PAGE_KEY)
        if hint is None:
            hint = cls(page)
            page.data[cls._PAGE_KEY] = hint
        return hint

    def __init__(self, page: ft.Page):
        self.page = page
        self._text = ft.Text(size=12, selectable=False)
        self._box = ft.Container(content=self._text, visible=False, width=_WIDTH)
        self._timer: threading.Timer | None = None
        self._token = 0   # cada entrada a una fila invalida las fichas pendientes de la anterior

    def attach(self, control: ft.Control, text: str, anchor_width: float) -> ft.GestureDetector:
        """Envuelve `control` para que muestre la ficha con `text` al pasar el ratón."""
        return ft.GestureDetector(
            content=control,
            on_enter=lambda e: self._schedule(e, text, anchor_width),
            on_exit=lambda e: self.hide(),
        )

    # ── Mostrar y ocultar ────────────────────────────────────────────────

    def _schedule(self, e: ft.HoverEvent, text: str, anchor_width: float):
        self._cancel()
        self._token += 1
        token = self._token
        row_left = (e.global_x or 0) - (e.local_x or 0)
        row_top = (e.global_y or 0) - (e.local_y or 0)
        self._timer = threading.Timer(_DELAY, self._show, args=(token, text, row_left, row_top, anchor_width))
        self._timer.daemon = True
        self._timer.start()

    def _show(self, token: int, text: str, row_left: float, row_top: float, anchor_width: float):
        if token != self._token:
            return   # el ratón ya salió o pasó a otra fila
        left = row_left + anchor_width + _GAP
        page_width = self.page.width or 0
        if page_width and left + _WIDTH > page_width - _GAP:
            left = max(_GAP, row_left - _WIDTH - _GAP)   # no cabe a la derecha: a la izquierda
        self._style()
        self._text.value = text
        self._box.left = left
        self._box.top = row_top
        self._box.visible = True
        if self._box not in self.page.overlay:   # la vista se reconstruye al cambiar el tema
            self.page.overlay.append(self._box)
        self._refresh()

    def hide(self):
        self._cancel()
        self._token += 1
        if self._box.visible:
            self._box.visible = False
            self._refresh()

    def _cancel(self):
        if self._timer:
            self._timer.cancel()
            self._timer = None

    def _style(self):
        """Colores de la paleta activa: se leen al mostrarse, no al crearse."""
        self._text.color = ft.Colors.with_opacity(0.85, T.PRIMARY)
        self._box.bgcolor = ft.Colors.with_opacity(0.94, T.SURFACE)
        self._box.border = ft.border.all(1, T.OUTLINE)
        self._box.border_radius = T.RADIUS
        self._box.padding = ft.padding.symmetric(horizontal=T.SPACE_M, vertical=T.SPACE_S)
        self._box.shadow = ft.BoxShadow(blur_radius=6, color=ft.Colors.with_opacity(0.08, T.ON_SURFACE))

    def _refresh(self):
        try:
            self.page.update()
        except Exception:
            pass   # la página se está cerrando o reconstruyendo
