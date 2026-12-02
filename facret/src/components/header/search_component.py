# =============================
# components/header/search_component.py
# =============================
import flet as ft
from typing import Callable, List, Optional

from components.panel import search_box
from config.theme import AppTheme as T


class SearchComponent:
    def __init__(
        self,
        page: ft.Page,
        placeholder: str = "Buscar en FACRET…",
        on_search: Optional[Callable] = None,
        suggestions: Optional[List[str]] = None,
        mobile_mode: bool = False
    ):
        self.page = page
        self.placeholder = placeholder
        self.on_search = on_search
        self.suggestions = suggestions or []
        self.mobile_mode = mobile_mode
        self.search_query = ""
        self._box, self.search_field = search_box(self.placeholder, self._on_search_change, filled=True, height=34)

    def build(self):
        return ft.Container(
            content=self._box,
            expand=True,
            padding=ft.padding.symmetric(horizontal=T.SPACE_L),
        )

    def _on_search_change(self, e):
        self.search_query = e.control.value
        if self.on_search:
            self.on_search(self.search_query)
