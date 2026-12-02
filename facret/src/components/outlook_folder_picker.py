# =============================
# components/outlook_folder_picker.py
# =============================
"""
Ventana flotante para elegir una carpeta de Outlook en un árbol.

- Muestra todas las cuentas y bandejas; abre de entrada el camino hasta la carpeta
  actual (o la Bandeja de entrada si no hay ninguna).
- Carga cada nivel al abrirlo, en un hilo aparte ("Cargando…"), para no congelar la app.
- La búsqueda recorre todas las carpetas la primera vez que se usa.
- Devuelve la ruta corta (Inbox\\…) si está en la Bandeja de entrada principal; si no, la completa.

Uso:
    OutlookFolderPicker(page, current_path, on_select=lambda path: ...,
                        on_close=lambda: ...).open()

`on_select(path)` se llama al pulsar "Usar carpeta". `on_close()` se llama siempre
al cerrarse (elegir, cancelar o ✕), después de `on_select`: sirve para reabrir el
diálogo desde el que se abrió el selector.
"""
import threading
from typing import Callable, Optional

import flet as ft

from components.icon import icon
from components.panel import icon_button, fui_label, floating_window
from config.theme import AppTheme as T
from logic.logger import get_logger
from logic.outlook_service import FolderNotFound, FolderNode, OutlookService, shorten_path

logger = get_logger(__name__)

_ROW_HEIGHT_TREE = 26
_INDENT = 14
_SEARCH_DEPTH = 8


class OutlookFolderPicker:
    def __init__(self, page: ft.Page, current_path: str, on_select: Callable[[str], None],
                 on_close: Optional[Callable[[], None]] = None,
                 service: Optional[OutlookService] = None):
        self.page = page
        self._service = service or OutlookService()
        self._current_path = (current_path or "").strip()
        self._on_select = on_select
        self._on_close = on_close

        self._children: dict[Optional[str], list[FolderNode]] = {}   # None = cuentas
        self._open_paths: set[str] = set()
        self._loading: set[str] = set()
        self._selected: Optional[FolderNode] = None
        self._inbox_path = ""          # ruta completa de la Bandeja de entrada principal
        self._all_loaded = False
        self._lock = threading.Lock()

        self._rows = ft.Column(spacing=0, scroll=ft.ScrollMode.AUTO, expand=True)
        self._search_field = ft.TextField(
            hint_text="Buscar carpeta…", dense=True, text_size=T.TEXT, height=34,
            prefix_icon=None, border_color=T.OUTLINE, border_radius=0, content_padding=8,
            on_change=lambda e: self._render(),
        )
        self._subtitle = fui_label("Conectando con Outlook…")
        self._path_text = ft.Text("—", size=12, font_family=T.FONT_NUMBERS, color=T.ON_SURFACE,
                                 selectable=True, expand=True)
        self._use_button = ft.FilledButton(
            content=ft.Text("USAR CARPETA", font_family=T.FONT_TITLES, size=14,
                            style=ft.TextStyle(letter_spacing=1.4)),
            style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=0), bgcolor=T.PRIMARY),
            disabled=True,
            on_click=self._use,
        )
        self._dlg: Optional[ft.AlertDialog] = None

    # ── Abrir y cerrar ────────────────────────────────────────────────────

    def open(self):
        body = ft.Column(
            [ft.Row([icon("search", size=14, color=T.ON_SURFACE_VARIANT),
                     ft.Container(content=self._search_field, expand=True)],
                    spacing=T.SPACE_S, vertical_alignment=ft.CrossAxisAlignment.CENTER),
             self._rows],
            spacing=T.SPACE_S, expand=True,
        )
        footer = ft.Column(
            [
                ft.Row([fui_label("Ruta"), self._path_text], spacing=T.SPACE_S),
                ft.Row([ft.Container(expand=True),
                        ft.TextButton(content=fui_label("Cancelar"), on_click=lambda e: self._close()),
                        self._use_button]),
            ],
            spacing=T.SPACE_S,
        )
        refresh_button = icon_button("refresh", "Volver a leer las carpetas de Outlook", lambda e: self._reload())
        self._dlg = floating_window(self.page, "Elegir carpeta de Outlook", self._subtitle,
                                     body, footer, actions=[refresh_button], on_close=self._after_close)
        self._rows.controls = [self._message_row("Cargando carpetas…")]
        self.page.open(self._dlg)
        threading.Thread(target=self._initial_load, daemon=True).start()

    def _close(self):
        if self._dlg:
            self.page.close(self._dlg)
        self._after_close()

    def _after_close(self):
        if self._on_close:
            self._on_close()

    def _use(self, e):
        if not self._selected:
            return
        path = shorten_path(self._selected.path, self._inbox_path) if self._inbox_path else self._selected.path
        logger.info("Carpeta de Outlook elegida: %s", path)
        self._on_select(path)
        self._close()

    def _reload(self):
        with self._lock:
            self._children.clear()
            self._open_paths.clear()
            self._all_loaded = False
        self._rows.controls = [self._message_row("Cargando carpetas…")]
        self._refresh(self._rows)
        threading.Thread(target=self._initial_load, daemon=True).start()

    # ── Carga (en hilos) ──────────────────────────────────────────────────

    def _initial_load(self):
        try:
            accounts = self._service.accounts()
            self._inbox_path = self._service.full_path("Inbox")
            with self._lock:
                self._children[None] = accounts
            target = self._service.full_path(self._current_path) if self._current_path else self._inbox_path
            notice = self._open_path(target)
            total = len(accounts)
            self._subtitle.value = (notice or f"Outlook · {total} cuenta{'s' if total != 1 else ''}").upper()
        except Exception as ex:
            logger.exception("No se pudo leer el árbol de carpetas de Outlook")
            self._subtitle.value = "SIN CONEXIÓN CON OUTLOOK"
            self._rows.controls = [self._message_row(f"No se pudo leer Outlook: {ex}", error=True)]
            self._refresh(self._subtitle, self._rows)
            return
        self._render()

    def _open_path(self, target: str) -> str:
        """Abre las carpetas desde la cuenta hasta `objetivo` y la deja elegida.
        Si un tramo no existe, abre hasta donde llega y devuelve un aviso."""
        parts = target.strip("\\").split("\\")
        path = "\\\\" + parts[0]
        for part in parts[1:]:
            try:
                children = self._load(path)
            except FolderNotFound:
                return "La carpeta actual ya no existe"
            self._open_paths.add(path)
            next_node = next((h for h in children if h.name.lower() == part.lower()), None)
            if next_node is None:
                return f'No existe "{part}" · elige otra carpeta'
            path = next_node.path
        self._selected = self._find_node(path)
        if self._selected and self._selected.has_children:   # se ven sus subcarpetas sin otro clic
            try:
                self._load(path)
                self._open_paths.add(path)
            except Exception:
                logger.warning("No se pudieron leer las subcarpetas de %s", path)
        return ""

    def _load(self, path: str) -> list[FolderNode]:
        with self._lock:
            if path in self._children:
                return self._children[path]
        children = self._service.subfolders(path)
        with self._lock:
            self._children[path] = children
        return children

    def _load_in_thread(self, path: str):
        def task():
            try:
                self._load(path)
            except Exception as ex:
                logger.exception("No se pudieron leer las subcarpetas de %s", path)
                self._subtitle.value = f"ERROR AL LEER {path.rsplit(chr(92), 1)[-1].upper()}: {ex}"
                self._refresh(self._subtitle)
            finally:
                self._loading.discard(path)
                self._render()
        self._loading.add(path)
        threading.Thread(target=task, daemon=True).start()

    def _load_all(self):
        """Para la búsqueda: recorre todas las carpetas hasta _PROFUNDIDAD_BUSQUEDA niveles."""
        def walk(nodes, level):
            for n in nodes:
                if n.has_children and level < _SEARCH_DEPTH:
                    try:
                        walk(self._load(n.path), level + 1)
                    except Exception:
                        logger.warning("No se pudo recorrer %s para la búsqueda", n.path)

        def task():
            walk(self._children.get(None, []), 0)
            self._all_loaded = True
            self._render()
        self._all_loaded = None   # en curso
        threading.Thread(target=task, daemon=True).start()

    # ── Pintar ────────────────────────────────────────────────────────────

    def _render(self):
        filter_text = (self._search_field.value or "").strip().lower()
        if filter_text:
            if self._all_loaded is False:
                self._load_all()
            rows = self._search_rows(filter_text)
        else:
            rows = []
            for account in self._children.get(None, []):
                self._tree_rows(account, rows)
        self._rows.controls = rows or [self._message_row("Sin carpetas")]
        n = self._selected
        self._path_text.value = (shorten_path(n.path, self._inbox_path) if (n and self._inbox_path) else
                                (n.path if n else "—"))
        self._use_button.disabled = n is None
        self._refresh(self._subtitle, self._rows, self._path_text, self._use_button)

    def _tree_rows(self, node: FolderNode, rows: list):
        is_open = node.path in self._open_paths
        rows.append(self._row(node, is_open))
        if not is_open:
            return
        if node.path in self._loading or node.path not in self._children:
            rows.append(self._message_row("Cargando…", level=node.level + 1))
            return
        for h in self._children[node.path]:
            self._tree_rows(h, rows)

    def _search_rows(self, filter_text: str) -> list:
        with self._lock:
            all_nodes = [n for items in self._children.values() for n in items]
        matches = [n for n in all_nodes if filter_text in n.name.lower()]
        rows = [self._row(n, False, show_path=True) for n in matches]
        if self._all_loaded is None:
            rows.append(self._message_row("Buscando en todas las carpetas…"))
        elif not rows:
            rows.append(self._message_row("Ninguna carpeta coincide"))
        return rows

    def _row(self, node: FolderNode, is_open: bool, show_path: bool = False) -> ft.Control:
        is_selected = self._selected is not None and self._selected.path == node.path
        level = 0 if show_path else node.level
        if node.has_children and not show_path:
            arrow = ft.Container(
                content=icon("chevron-down" if is_open else "chevron-right", size=14, color=T.ON_SURFACE_VARIANT),
                on_click=lambda e, n=node: self._toggle(n),
                tooltip="Cerrar" if is_open else "Abrir",
            )
        else:
            arrow = ft.Container(width=14)
        symbol = "account" if node.level == 0 else ("folder-opened" if is_open and node.has_children else "folder")
        name = node.name.upper() if node.level == 0 else node.name
        labels = [ft.Text(name, size=T.TEXT, color=T.ON_SURFACE, no_wrap=True,
                         weight=ft.FontWeight.W_600 if (is_selected or node.level == 0) else None)]
        if show_path:
            parent = shorten_path(node.path.rsplit("\\", 1)[0], self._inbox_path) if self._inbox_path else ""
            labels.append(ft.Text(parent, size=11, color=T.ON_SURFACE_VARIANT, no_wrap=True,
                                 overflow=ft.TextOverflow.ELLIPSIS, expand=True))
        return ft.Container(
            content=ft.Row(
                [
                    ft.Container(width=_INDENT * level),
                    arrow,
                    icon(symbol, size=15, color=T.ACCENT if is_selected else T.PRIMARY),
                    ft.Row(labels, spacing=T.SPACE_S, expand=True),
                    ft.Text("" if node.count is None or node.level == 0 else str(node.count),
                            size=12, font_family=T.FONT_NUMBERS,
                            color=T.ACCENT if is_selected else T.ON_SURFACE_VARIANT),
                ],
                spacing=6,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            height=_ROW_HEIGHT_TREE,
            padding=ft.padding.only(left=6, right=8),
            bgcolor=ft.Colors.with_opacity(0.08, T.ACCENT) if is_selected else None,
            border=ft.border.only(left=ft.BorderSide(3, T.ACCENT if is_selected else ft.Colors.TRANSPARENT)),
            on_click=lambda e, n=node: self._select(n),
            ink=True,
            tooltip=f"{node.count} elementos" if node.count else None,
        )

    def _message_row(self, labels: str, level: int = 0, error: bool = False) -> ft.Control:
        return ft.Container(
            content=ft.Text(labels, size=12, italic=not error, color=T.ERROR if error else T.ON_SURFACE_VARIANT),
            height=_ROW_HEIGHT_TREE if not error else None,
            padding=ft.padding.only(left=6 + _INDENT * level + 20),
            alignment=ft.alignment.center_left,
        )

    # ── Interacción ───────────────────────────────────────────────────────

    def _toggle(self, node: FolderNode):
        if node.path in self._open_paths:
            self._open_paths.discard(node.path)
        else:
            self._open_paths.add(node.path)
            if node.path not in self._children:
                self._load_in_thread(node.path)
        self._render()

    def _select(self, node: FolderNode):
        self._selected = node
        if self._search_field.value:          # al elegir desde la búsqueda, se vuelve al árbol abierto ahí
            self._search_field.value = ""
            self._open_ancestors(node.path)
            self._refresh(self._search_field)
        elif node.has_children and node.path not in self._open_paths:
            self._open_paths.add(node.path)
            if node.path not in self._children:
                self._load_in_thread(node.path)
        self._render()

    def _open_ancestors(self, path: str):
        parts = path.strip("\\").split("\\")
        for i in range(1, len(parts)):
            self._open_paths.add("\\\\" + "\\".join(parts[:i]))

    def _find_node(self, path: str) -> Optional[FolderNode]:
        with self._lock:
            for items in self._children.values():
                for n in items:
                    if n.path.lower() == path.lower():
                        return n
        return None

    @staticmethod
    def _refresh(*widgets):
        for c in widgets:
            try:
                c.update()
            except Exception:
                pass   # todavía no está en pantalla o ya se cerró
