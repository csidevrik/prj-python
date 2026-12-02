# =============================
# components/header/window_controls.py
# =============================
"""
Botones de la ventana para la barra de título propia: minimizar, maximizar/restaurar
y cerrar, como los de Windows (46 px de ancho, todo el alto de la barra; cerrar se
pone rojo al pasar el ratón).

El arrastre de la ventana NO está aquí: lo hace ft.WindowDragArea alrededor del
header (components/header/responsive_header.py), que le pide a Windows el arrastre
nativo; por eso también funcionan acomodarla en un borde y el doble clic para maximizar.

Flet no siempre se entera de que la ventana cambió por fuera (doble clic, Win + flechas,
restaurar desde la barra de tareas): on_event sigue esos cambios para que el ícono de
maximizar/restaurar y los valores de page.window queden al día.
"""
import flet as ft
from flet.core.page import WindowEvent, WindowEventType

from components.icon import icon
from config.theme import AppTheme as T

BUTTON_WIDTH = 46   # el de Windows 11


class WindowControls:
    def __init__(self, page: ft.Page, height: int):
        self.page = page
        self.height = height
        self._maximized = bool(page.window.maximized)
        self._max_glyph = icon(self._max_icon_name(), size=14, color=T.ON_SURFACE)
        self._max_button: ft.Container | None = None

    def build(self) -> ft.Row:
        self.page.window.on_event = self._on_window_event
        self._max_button = self._button(self._max_glyph, self._max_tooltip(), self._toggle_maximize)
        return ft.Row(
            [
                self._button(icon("chrome-minimize", size=14, color=T.ON_SURFACE), "Minimizar", self._minimize),
                self._max_button,
                self._button(icon("chrome-close", size=14, color=T.ON_SURFACE), "Cerrar", self._close,
                             danger=True),
            ],
            spacing=0,
        )

    # ── Botones ───────────────────────────────────────────────────────────

    def _button(self, glyph: ft.Text, tooltip: str, on_click, danger: bool = False) -> ft.Container:
        def on_hover(e):
            hovering = e.data == "true"
            if danger:
                e.control.bgcolor = T.WINDOW_CLOSE_HOVER if hovering else None
                glyph.color = T.ON_ERROR if hovering else T.ON_SURFACE
            else:
                e.control.bgcolor = T.SECONDARY_CONTAINER if hovering else None
            e.control.update()

        return ft.Container(
            content=glyph,
            width=BUTTON_WIDTH,
            height=self.height,
            alignment=ft.alignment.center,
            tooltip=tooltip,
            on_hover=on_hover,
            on_click=on_click,
        )

    def _minimize(self, e):
        self.page.window.minimized = True
        self.page.update()

    def _toggle_maximize(self, e):
        self.page.window.maximized = not self._maximized
        self.page.update()

    def _close(self, e):
        self.page.window.close()

    # ── Cambios hechos por fuera (doble clic, Win + flechas, barra de tareas) ──

    def _on_window_event(self, e: WindowEvent):
        if e.type == WindowEventType.MAXIMIZE:
            self._set_maximized(True)
        elif e.type == WindowEventType.UNMAXIMIZE:
            self._set_maximized(False)
        elif e.type == WindowEventType.RESTORE:
            # al volver de minimizada: el próximo "minimizar" debe enviarse de nuevo
            self.page.window.minimized = False

    def _set_maximized(self, value: bool):
        self._maximized = value
        self.page.window.maximized = value
        self._max_glyph.value = icon(self._max_icon_name()).value
        if self._max_button:
            self._max_button.tooltip = self._max_tooltip()
            try:
                self._max_button.update()
            except Exception:
                pass   # la barra se está reconstruyendo

    def _max_icon_name(self) -> str:
        return "chrome-restore" if self._maximized else "chrome-maximize"

    def _max_tooltip(self) -> str:
        return "Restaurar" if self._maximized else "Maximizar"
