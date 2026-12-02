# =============================
# components/settings_panel.py
# =============================
"""
Pantalla Configuración de FACRET, armada desde config/settings_schema.py.

Recorre la lista de opciones por grupo (Datos, Outlook, Apariencia) y usa el
editor de cada tipo:
  - FOLDER          → explorador de carpetas de Windows
  - OUTLOOK_FOLDER  → árbol de carpetas de Outlook (components/outlook_folder_picker.py)
  - EMAIL           → diálogo con un campo; si el correo no es válido, no se cierra
  - PALETTE         → tarjetas de paleta
  - CONFIG_FILE     → solo muestra dónde está el archivo (no se abre ni se mueve)

Todo cambio se guarda con logic/settings.save_setting(), que valida antes de
guardar: un valor que la app no puede usar nunca llega a la configuración.

Cambio de paleta: AppTheme.apply_palette(name) cambia todos los colores, se guarda
("paleta") y se reconstruye la vista; gui.py aplica la paleta guardada al arrancar.
"""
import flet as ft

from components.icon import icon
from components.outlook_folder_picker import OutlookFolderPicker
from components.panel import page_header, single_column_page, text_button
from components.settings_form import setting_label, setting_row, settings_group
from config.settings_schema import (CONFIG_FILE, EMAIL, FOLDER, GROUPS, OUTLOOK_FOLDER, PALETTE,
                                    SETTINGS, Setting, setting_by_key)
from config.theme import DEFAULT_PALETTE, PALETTES, AppTheme as T
from logic import config_manager
from logic.config_manager import load_config
from logic.logger import get_logger
from logic.settings import save_setting

logger = get_logger(__name__)

_CARD_WIDTH = 200


class SettingsPanel:
    def __init__(self, page: ft.Page):
        self.page = page
        self._body = ft.Column(spacing=T.SPACE_M, tight=True)
        self._message = ft.Text("", size=T.TEXT_SMALL, color=T.ERROR, visible=False, selectable=True)
        # Explorador de carpetas de Windows (FOLDER). Va en el overlay de la página.
        self._folder_setting: Setting | None = None
        self._folder_picker = ft.FilePicker(on_result=self._on_folder_picked)
        page.overlay.append(self._folder_picker)

    # ── Build ─────────────────────────────────────────────────────────────

    def build(self) -> ft.Control:
        self._refresh(update=False)
        return single_column_page(
            page_header("gear", "Configuración", "Apariencia y datos de FACRET"),
            # "Acerca de FACRET" está en el menú "…" del pie del menú lateral (components/about_window.py)
            ft.Column([self._message, self._body], spacing=T.SPACE_S, tight=True),
        )

    def _refresh(self, update: bool = True):
        """Vuelve a leer la configuración y redibuja los grupos con los valores actuales."""
        config = load_config()
        self._body.controls = [
            settings_group(name, icon_name,
                           [self._build_row(s, config.get(s.key, "")) for s in SETTINGS if s.group == name])
            for name, icon_name in GROUPS
        ]
        if update:
            self._update(self._body)

    def _build_row(self, setting: Setting, value: str) -> ft.Control:
        if setting.kind == FOLDER:
            return setting_row(setting, value, text_button(
                "folder-opened", "Cambiar…", lambda e, s=setting: self._pick_folder(s)))
        if setting.kind == OUTLOOK_FOLDER:
            return setting_row(setting, value, text_button(
                "folder-opened", "Cambiar…", lambda e, s=setting, v=value: self._pick_outlook_folder(s, v),
                tooltip="Elegir en el árbol de carpetas de Outlook"))
        if setting.kind == EMAIL:
            return setting_row(setting, value, text_button(
                "edit", "Editar", lambda e, s=setting, v=value: self._edit_text(s, v)))
        if setting.kind == CONFIG_FILE:
            return setting_row(setting, str(config_manager.CONFIG_PATH))   # solo se muestra
        if setting.kind == PALETTE:
            return self._build_palette_row(setting)
        raise ValueError(f"Tipo de opción sin editor: {setting.kind}")

    # ── Guardar ───────────────────────────────────────────────────────────

    def _save(self, setting: Setting, value: str) -> str | None:
        """Guarda con validación; muestra el error arriba si no se pudo. Devuelve el error o None."""
        error = save_setting(setting, value)
        self._show_message(error)
        if not error:
            if setting.key == "carpeta_trabajo":
                on_change = (self.page.data or {}).get("on_config_change")   # barra de arriba y menú lateral
                if on_change:
                    on_change()
            self._refresh()
        return error

    def _show_message(self, text: str | None):
        self._message.value = text or ""
        self._message.visible = bool(text)
        self._update(self._message)

    # ── Editores ──────────────────────────────────────────────────────────

    def _pick_folder(self, setting: Setting):
        self._folder_setting = setting
        self._folder_picker.get_directory_path(dialog_title=setting.label)

    def _on_folder_picked(self, e: ft.FilePickerResultEvent):
        if e.path and self._folder_setting:
            self._save(self._folder_setting, e.path)

    def _pick_outlook_folder(self, setting: Setting, current: str):
        OutlookFolderPicker(self.page, current, lambda path: self._save(setting, path)).open()

    def _edit_text(self, setting: Setting, current: str):
        field = ft.TextField(label=setting.label, value=current, text_size=T.TEXT, dense=True,
                             autofocus=True, helper_text=setting.description)

        def save(e):
            error = save_setting(setting, field.value)
            if error:                       # el diálogo no se cierra: el valor no sirve
                field.error_text = error
                field.update()
                return
            self.page.close(dlg)
            self._show_message(None)
            self._refresh()

        field.on_submit = save
        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Text(setting.label, size=T.TEXT_TITLE, weight=ft.FontWeight.W_600),
            content=ft.Container(content=field, width=440),
            actions=[ft.TextButton("Cancelar", on_click=lambda e: self.page.close(dlg)),
                     ft.FilledButton("Guardar", on_click=save)],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        self.page.open(dlg)

    # ── Paletas ───────────────────────────────────────────────────────────

    def _build_palette_row(self, setting: Setting) -> ft.Control:
        reset = text_button("refresh", "Restablecer predeterminada",
                            lambda e: self._apply_palette(DEFAULT_PALETTE),
                            tooltip=f"Volver a la paleta {DEFAULT_PALETTE}")
        return ft.Container(
            content=ft.Row(
                [
                    ft.Column([setting_label(setting), reset], spacing=T.SPACE_S, tight=True),
                    # Tarjetas de paleta (se acomodan solas al ancho disponible)
                    ft.Row([self._build_theme_card(p) for p in PALETTES],
                           wrap=True, spacing=T.SPACE_M, run_spacing=T.SPACE_M, expand=True),
                ],
                spacing=T.SPACE_L,
                vertical_alignment=ft.CrossAxisAlignment.START,
            ),
            padding=T.SPACE_M,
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

    def _apply_palette(self, name: str):
        # 1. El tema cambia TODOS sus colores (la lógica vive en config/theme.py)
        name = T.apply_palette(name)
        # 2. Guardarla para el próximo arranque (con la misma validación que las demás opciones)
        if self._save_palette(name):
            return
        # 3. Esquema Material de Flet y reconstruir toda la UI con los colores nuevos
        self.page.theme = T.get_theme()
        on_rebuild = (self.page.data or {}).get("on_theme_change")
        if on_rebuild:
            on_rebuild()

    def _save_palette(self, name: str) -> str | None:
        error = save_setting(setting_by_key("paleta"), name)
        self._show_message(error)
        return error

    # ── Utilidades ────────────────────────────────────────────────────────

    @staticmethod
    def _update(control: ft.Control):
        try:
            control.update()
        except Exception:
            pass   # todavía no está en pantalla
