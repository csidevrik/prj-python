# =============================
# components/sidebar.py
# =============================
import flet as ft
from typing import Callable, Optional

from components.icon import icon
from components.panel import fui_label, icon_button, search_box
from config.menu_config import MENU_ITEMS, flat_menu
from config.theme import AppTheme as T
from logic.folder_stats import get_folder_stats
from logic.logger import get_logger

logger = get_logger(__name__)


# Datos del usuario — en el futuro vendrán de un modelo/sesión real
_USER_NAME    = "Carlos Sigua"
_USER_EMAIL   = "csigua@emov.gob.ec"
_USER_INITIALS = "CS"

_NAV_ROW_HEIGHT = 36


class DriveSidebarComponent:
    """Menú lateral: búsqueda, páginas, almacenamiento de la carpeta de trabajo y usuario.
    La página abierta se marca con la barra tomate (AppTheme.ACCENT), igual que lo
    elegido en el resto de la app."""

    def __init__(self, page: ft.Page, carpeta_trabajo: str = ""):
        self.page = page
        self.carpeta_trabajo = carpeta_trabajo
        self.selected_item = "home"
        self._expanded = True
        self._sidebar_width = 240
        self.on_nav_change: Optional[Callable[[str], None]] = None

        # ── Search widgets ────────────────────────────────────────────────
        self._search_box, self._search_field = search_box("Buscar en el menú…", self._on_search_change)
        self._results_list = ft.Column(controls=[], spacing=0)
        self._results_card = ft.Container(content=self._results_list, visible=False)
        self._nav_column = ft.Column([], spacing=0)

        # ── Storage section reference (para actualizar sin reconstruir) ────
        self._storage_container = None

    # ── Build ─────────────────────────────────────────────────────────────

    def build(self):
        self._nav_column.controls = self._build_nav_items()
        self._storage_container = self._build_storage_section()

        self._container = ft.Container(
            width=self._sidebar_width,
            # SIN expand=True aquí: dentro de un Row, expand afecta el ANCHO.
            # La altura la hereda del Row padre que sí tiene expand=True.
            clip_behavior=ft.ClipBehavior.HARD_EDGE,
            content=ft.Column(
                [
                    ft.Container(
                        content=ft.Row([self._search_box]),
                        padding=ft.padding.symmetric(horizontal=T.SPACE_M, vertical=T.SPACE_M),
                    ),
                    self._results_card,
                    self._nav_column,
                    ft.Container(expand=True),          # empuja el pie al fondo
                    ft.Divider(height=1, color=T.OUTLINE),
                    self._storage_container,
                    ft.Divider(height=1, color=T.OUTLINE),
                    self._build_user_footer(),
                ],
                spacing=0,
                expand=True,
            ),
            bgcolor=T.SURFACE,
            border=ft.border.only(right=ft.BorderSide(1, T.OUTLINE)),
        )
        return self._container

    # ── Nav items ─────────────────────────────────────────────────────────

    def _build_nav_items(self):
        return [self._nav_row(item.key, item.icon, item.label, self._on_nav_click) for item in MENU_ITEMS]

    def _nav_row(self, key: str, icon_name: str, text: str, on_click, subtitle: str | None = None):
        """Fila del menú. La página abierta: barra tomate a la izquierda y fondo tomate muy suave."""
        is_selected = self.selected_item == key

        def on_hover(e):
            if not is_selected:
                e.control.bgcolor = T.SECONDARY_CONTAINER if e.data == "true" else None
                e.control.update()

        labels = [ft.Text(text.upper(), font_family=T.FONT_TITLES, size=15,
                          style=ft.TextStyle(letter_spacing=1.1),
                          color=T.ON_SURFACE if is_selected else T.ON_SURFACE_VARIANT)]
        if subtitle:
            labels.append(ft.Text(subtitle, size=T.TEXT_SMALL, color=T.ON_SURFACE_VARIANT))
        return ft.Container(
            content=ft.Row(
                [icon(icon_name, size=16, color=T.ACCENT if is_selected else T.PRIMARY),
                 ft.Column(labels, spacing=0, tight=True)],
                spacing=T.SPACE_M,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            height=_NAV_ROW_HEIGHT if not subtitle else None,
            padding=ft.padding.only(left=T.SPACE_L, right=T.SPACE_S, top=T.SPACE_XS, bottom=T.SPACE_XS),
            bgcolor=ft.Colors.with_opacity(0.08, T.ACCENT) if is_selected else None,
            border=ft.border.only(left=ft.BorderSide(3, T.ACCENT if is_selected else ft.Colors.TRANSPARENT)),
            on_click=lambda e, k=key: on_click(k),
            on_hover=on_hover,
            ink=True,
        )

    def select(self, key: str):
        """Marca `key` como página abierta (también cuando se llega desde fuera del menú)."""
        if key == self.selected_item:
            return
        self.selected_item = key
        self._nav_column.controls = self._build_nav_items()
        try:
            self._nav_column.update()
        except Exception:
            pass   # todavía no está en pantalla

    # ── Storage section ───────────────────────────────────────────────────

    def refresh_storage_section(self):
        """Actualiza el storage section sin reconstruir todo el sidebar."""
        if self._storage_container is None:
            return
        new_storage = self._build_storage_section()
        self._storage_container.content = new_storage.content
        self._storage_container.update()

    def _storage_row(self, icon_name: str, text: str, strong: bool = False) -> ft.Control:
        return ft.Row(
            [icon(icon_name, size=13, color=T.ON_SURFACE_VARIANT),
             ft.Text(text, size=T.TEXT_SMALL + 1, font_family=T.FONT_NUMBERS,
                     weight=ft.FontWeight.W_600 if strong else None,
                     color=T.ON_SURFACE if strong else T.ON_SURFACE_VARIANT)],
            spacing=T.SPACE_S,
        )

    def _build_storage_section(self):
        """Tamaño, archivos y carpetas de la carpeta de trabajo."""
        stats = get_folder_stats(self.carpeta_trabajo) if self.carpeta_trabajo else None
        if stats:
            size_text = stats.tamanio_str
            files_text = f"{stats.num_archivos} archivo{'s' if stats.num_archivos != 1 else ''}"
            folders_text = f"{stats.num_carpetas} carpeta{'s' if stats.num_carpetas != 1 else ''}"
        else:
            size_text, files_text, folders_text = "Sin datos", "0 archivos", "0 carpetas"

        return ft.Container(
            content=ft.Column(
                [
                    ft.Row(
                        [fui_label("Almacenamiento"),
                         icon_button("refresh", "Actualizar almacenamiento",
                                     lambda e: self.refresh_storage_section())],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    self._storage_row("database", size_text, strong=True),
                    self._storage_row("file", files_text),
                    self._storage_row("folder", folders_text),
                ],
                spacing=T.SPACE_XS,
            ),
            padding=ft.padding.only(left=T.SPACE_L, right=T.SPACE_S, top=T.SPACE_XS, bottom=T.SPACE_M),
        )

    # ── User footer ───────────────────────────────────────────────────────

    def _popup_item(self, icon_name: str, text: str, handler, color: str | None = None) -> ft.PopupMenuItem:
        return ft.PopupMenuItem(
            content=ft.Row([icon(icon_name, size=14, color=color or T.ON_SURFACE_VARIANT),
                            ft.Text(text, size=T.TEXT, color=color or T.ON_SURFACE)],
                           spacing=T.SPACE_S),
            on_click=handler,
        )

    def _build_user_footer(self):
        """Pie fijo al fondo: nombre y correo del usuario, y un menú de opciones."""
        popup = ft.PopupMenuButton(
            content=icon("ellipsis", size=16, color=T.ON_SURFACE_VARIANT),
            tooltip="Opciones",
            items=[
                self._popup_item("person", "Perfil", lambda e: self._on_system_nav("profile")),
                self._popup_item("gear", "Configuración", lambda e: self._on_system_nav("settings")),
                self._popup_item("question", "Ayuda", lambda e: self._on_system_nav("help")),
                ft.PopupMenuItem(),  # separador
                self._popup_item("sign-out", "Cerrar sesión", self._on_logout, T.ERROR),
            ],
        )
        return ft.Container(
            content=ft.Row(
                [
                    T.avatar_style(_USER_INITIALS, size=30),
                    ft.Column(
                        [ft.Text(_USER_NAME, size=T.TEXT, color=T.ON_SURFACE, no_wrap=True),
                         ft.Text(_USER_EMAIL, size=T.TEXT_SMALL, color=T.ON_SURFACE_VARIANT, no_wrap=True)],
                        spacing=0, tight=True, expand=True,
                    ),
                    popup,
                ],
                spacing=T.SPACE_S,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            padding=ft.padding.symmetric(horizontal=T.SPACE_M, vertical=T.SPACE_S),
        )

    # ── Search logic ──────────────────────────────────────────────────────

    def _on_search_change(self, e):
        query = e.control.value.strip().lower()
        if not query:
            self._results_card.visible = False
            self._nav_column.visible = True
            self._results_list.controls = []
        else:
            matches = [(item, parent) for item, parent in flat_menu() if query in item.label.lower()]
            self._results_list.controls = [
                self._nav_row(item.key, item.icon, item.label, self._on_result_click,
                              subtitle=f"en {parent.label}" if parent else None)
                for item, parent in matches
            ]
            self._results_card.visible = bool(matches)
            self._nav_column.visible = False
        self.page.update()

    def _on_result_click(self, key: str):
        self._search_field.value = ""
        self._results_card.visible = False
        self._results_list.controls = []
        self._nav_column.visible = True
        self._on_nav_click(key)

    # ── Nav click ─────────────────────────────────────────────────────────

    def _on_nav_click(self, key: str):
        self.selected_item = key
        self._nav_column.controls = self._build_nav_items()
        if self.on_nav_change:
            self.on_nav_change(key)
        self.page.update()

    def _on_system_nav(self, key: str):
        """Navega a secciones del sistema (settings, profile, help)."""
        if self.on_nav_change:
            self.on_nav_change(key)

    def _on_logout(self, e):
        logger.debug("Cerrar sesión pulsado (sin implementar)")

    # ── Misc ──────────────────────────────────────────────────────────────

    def _toggle_sidebar(self, e):
        self._expanded = not self._expanded
        self._container.width = self._sidebar_width if self._expanded else 0
        self._container.update()
