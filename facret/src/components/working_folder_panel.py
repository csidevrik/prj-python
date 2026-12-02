# =============================
# components/working_folder_panel.py
# =============================
import flet as ft

from components.icon import icon
from components.panel import fui_label, icon_button
from config.settings_schema import setting_by_key
from config.theme import AppTheme as T
from logic.config_manager import load_config
from logic.settings import save_setting


class WorkingFolderPanel:
    """Barra global con la carpeta de trabajo: ver la ruta, refrescar y cambiarla."""

    def __init__(self, page: ft.Page):
        self.page = page
        self._config = load_config()
        self._current_folder = self._config.get("carpeta_trabajo", "")

        # File Picker para seleccionar carpeta
        self._picker = ft.FilePicker(on_result=self._on_picker_result)
        page.overlay.append(self._picker)

        # Referencias a callbacks
        self.on_folder_changed = None

    def _on_browse_click(self, e):
        """Abre el diálogo de selección de carpeta."""
        self._picker.get_directory_path()

    def _on_picker_result(self, e: ft.FilePickerResultEvent):
        """Maneja la selección de carpeta desde el File Picker."""
        if e.path:
            self._current_folder = e.path
            self._save_folder_and_notify()

    def _save_folder_and_notify(self):
        """Guarda la carpeta (con la misma validación que Configuración) y notifica a los observadores."""
        if save_setting(setting_by_key("carpeta_trabajo"), self._current_folder):
            self.update()   # no se guardó: vuelve a mostrar la carpeta anterior
            return

        # Notificar a gui.py para actualizar sidebar
        if "on_config_change" in self.page.data:
            self.page.data["on_config_change"]()

        # Actualizar el panel
        self.update()

    def update(self):
        """Recarga la carpeta actual desde config."""
        self._config = load_config()
        self._current_folder = self._config.get("carpeta_trabajo", "")
        if hasattr(self, '_folder_text'):
            self._folder_text.value = self._current_folder or "No seleccionada"
            self._folder_text.update()

    def build(self) -> ft.Control:
        """Construye la barra de carpeta de trabajo."""
        self._folder_text = ft.Text(
            value=self._current_folder or "No seleccionada",
            size=T.TEXT_SMALL + 1,
            font_family=T.FONT_NUMBERS,
            color=T.ON_SURFACE,
            expand=True,
            max_lines=1,
            overflow=ft.TextOverflow.ELLIPSIS,
            selectable=True,
        )

        return ft.Container(
            content=ft.Row(
                [
                    icon("folder-opened", size=16, color=T.PRIMARY),
                    fui_label("Carpeta de trabajo"),
                    self._folder_text,
                    icon_button("refresh", "Actualizar", lambda e: self.update()),
                    icon_button("folder", "Cambiar carpeta", self._on_browse_click),
                ],
                spacing=T.SPACE_S,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            height=38,
            padding=ft.padding.symmetric(horizontal=T.SPACE_L),
            bgcolor=T.SOFT_BACKGROUND,
            border=ft.border.only(bottom=ft.BorderSide(1, T.OUTLINE)),
        )
