# =============================
# pages/facs_manager_page.py
# =============================
import flet as ft
import threading
from config.theme import AppTheme as T
from components.icon import icon
from components.info_hint import InfoHint
from components.panel import (ActivityLog, page_header, two_column_page, group_separator,
                              group_title, panel_title)
from logic import facs_manager as fm
from logic.config_manager import load_config
from logic.logger import get_logger

logger = get_logger(__name__)


# ── Definición de acciones ─────────────────────────────────────────────────────
# Para agregar una acción nueva: añade un dict aquí.
#   grupo     → paso del trabajo en que aparece (ver GRUPOS)
#   icon      → nombre del ícono en components/icon.py (Codicons)
#   peligrosa → True si borra o renombra archivos: pide confirmación antes de ejecutar
GROUPS = ["Revisar", "Limpiar", "Renombrar", "Procesar"]

ACTIONS = [
    {
        "key":   "firefox",
        "group": "Revisar",
        "label": "Ver PDFs en Firefox",
        "desc":  "Abre todos los PDFs de la carpeta en Firefox, ordenados por fecha de modificación.",
        "icon":  "file-pdf",
        "fn":    lambda folder, log: fm.open_pdf_with_firefox(folder, log),
    },
    {
        "key":   "chrome",
        "group": "Revisar",
        "label": "Ver PDFs en Chrome",
        "desc":  "Abre todos los PDFs de la carpeta en Chrome, ordenados por fecha de modificación.",
        "icon":  "file-pdf",
        "fn":    lambda folder, log: fm.open_pdf_with_chrome(folder, log),
    },
    {
        "key":   "dupes",
        "group": "Limpiar",
        "label": "Eliminar duplicados",
        "desc":  "Detecta y elimina archivos duplicados por hash SHA-256. Conserva el más antiguo.",
        "icon":  "trash",
        "dangerous": True,
        "fn":    lambda folder, log: fm.remove_duplicate_files(folder, log),
    },
    {
        "key":   "prefix",
        "group": "Limpiar",
        "label": 'Quitar prefijo "RIDE_"',
        "desc":  'Renombra todos los PDFs quitando el prefijo "RIDE_" del nombre.',
        "icon":  "whole-word",
        "dangerous": True,
        "fn":    lambda folder, log: fm.remove_prefix_files_pdf(folder, "RIDE_", log),
    },
    {
        "key":   "rename",
        "group": "Renombrar",
        "label": "Renombrar con XML",
        "desc":  "Renombra pares XML+PDF usando los atributos del XML (estab, ptoEmi, secuencial, instalación).",
        "icon":  "rename",
        "dangerous": True,
        "fn":    lambda folder, log: fm.rename_files_with_attributes(folder, log),
    },
    {
        "key":   "rename_no_prefix",
        "group": "Renombrar",
        "label": "Renombrar sin prefijo FAC",
        "desc":  "Renombra facturas solo con el número compuesto para sistema interno: 001003001234",
        "icon":  "symbol-numeric",
        "dangerous": True,
        "fn":    lambda folder, log: fm.rename_files_without_prefix(folder, log),
    },
    {
        "key":   "proc_fac",
        "group": "Procesar",
        "label": "Procesar documentos XML",
        "desc":  "Detecta y procesa facturas + notas de crédito de ETAPA EP. Genera JSON + CSV ordenados por código.",
        "icon":  "file-code",
        "fn":    lambda folder, log: fm.process_all_xml_documents(folder, log),
    },
    {
        "key":   "proc_ret",
        "group": "Procesar",
        "label": "Procesar retenciones XML",
        "desc":  "Limpia y procesa XMLs de retenciones. Genera retenciones.json + retenciones.csv.",
        "icon":  "file-text",
        "fn":    lambda folder, log: fm.process_all_xml_rets(folder, log),
    },
]

_ACTIONS_WIDTH = 300


class FacsManagerPage:
    def __init__(self, page: ft.Page):
        self.page = page
        self._running = False
        self._rows: list[ft.Container] = []   # filas de acciones, para desactivarlas
        self._activity_log = ActivityLog(logger)
        self._info_hint = InfoHint.for_page(page)   # descripción de cada acción, a la derecha

    # ── Build ──────────────────────────────────────────────────────────────

    def build(self) -> ft.Control:
        return two_column_page(
            page_header("folder-library", "Gestión FACS",
                              "Procesamiento de facturas y retenciones XML del SRI Ecuador"),
            self._build_actions_panel(),
            self._activity_log.build(),
            left_width=_ACTIONS_WIDTH,
        )

    # ── Acciones ───────────────────────────────────────────────────────────

    def _build_actions_panel(self):
        widgets = [panel_title("play-circle", "Acciones")]
        for n, group in enumerate(GROUPS, start=1):
            if n > 1:
                widgets.append(group_separator())
            widgets.append(group_title(n, group))
            for action in ACTIONS:
                if action["group"] == group:
                    row = self._build_action_row(action)
                    self._rows.append(row)
                    widgets.append(self._info_hint.attach(row, self._description(action),
                                                          anchor_width=_ACTIONS_WIDTH))

        return ft.Container(
            content=ft.Column(widgets, spacing=0, tight=True),
            **T.get_panel_style(),
            padding=ft.padding.only(bottom=T.SPACE_XS),
        )

    @staticmethod
    def _description(action: dict) -> str:
        text = action["desc"]
        if action.get("dangerous"):
            text += "\nPide confirmación antes de ejecutar."
        return text

    def _build_action_row(self, action: dict) -> ft.Container:
        def on_hover(e):
            e.control.bgcolor = T.SECONDARY_CONTAINER if e.data == "true" else None
            e.control.update()

        return ft.Container(
            content=ft.Row(
                [
                    icon(action["icon"], size=16, color=T.PRIMARY),
                    ft.Text(action["label"], size=T.TEXT, color=T.ON_SURFACE, expand=True),
                ],
                spacing=T.SPACE_S,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            height=T.ROW_HEIGHT,
            margin=ft.margin.symmetric(horizontal=T.SPACE_XS),
            padding=ft.padding.only(left=T.SPACE_L, right=T.SPACE_S),
            border_radius=T.RADIUS,
            on_hover=on_hover,
            on_click=lambda e, a=action: self._request_run(a),
            ink=True,
        )

    # ── Action execution ───────────────────────────────────────────────────

    def _request_run(self, action: dict):
        self._info_hint.hide()   # al hacer clic se abre un diálogo y el ratón puede no "salir" de la fila
        folder = load_config().get("carpeta_trabajo", "").strip()
        if not folder:
            self._log("Selecciona una carpeta de trabajo desde el panel superior.")
            return
        if self._running:
            self._log("Hay una accion en curso. Espera a que termine.")
            return
        if not action.get("dangerous"):
            self._run_action(action, folder)
            return

        def close(e, run: bool):
            self.page.close(dlg)
            if run:
                self._run_action(action, folder)

        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Text(f"¿{action['label']}?", size=T.TEXT_TITLE, weight=ft.FontWeight.W_600),
            content=ft.Column(
                [
                    ft.Text(action["desc"], size=T.TEXT),
                    ft.Text("Carpeta:", size=T.TEXT_SMALL, color=T.ON_SURFACE_VARIANT),
                    ft.Text(folder, size=T.TEXT, weight=ft.FontWeight.W_600, selectable=True),
                ],
                spacing=T.SPACE_S,
                tight=True,
                width=420,
            ),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda e: close(e, False)),
                ft.FilledButton("Sí, ejecutar", on_click=lambda e: close(e, True)),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
            shape=ft.RoundedRectangleBorder(radius=T.RADIUS * 2),
        )
        self.page.open(dlg)

    def _run_action(self, action: dict, folder: str):
        self._log(f"[{action['label']}] Iniciando en: {folder}")
        self._set_running(True)
        threading.Thread(
            target=self._execute_in_thread,
            args=(action, folder),
            daemon=True,
        ).start()

    def _execute_in_thread(self, action: dict, folder: str):
        try:
            action["fn"](folder, self._log)
            logger.info("Acción terminada: %s", action["label"])
        except Exception as ex:
            logger.exception("Falló la acción %s en %s", action["label"], folder)
            self._show(f"Error: {ex}")
        finally:
            self._set_running(False)

    def _set_running(self, value: bool):
        """Mientras una acción corre, las demás se ven apagadas y no responden."""
        self._running = value
        for row in self._rows:
            row.disabled = value
            row.opacity = 0.45 if value else 1
            row.bgcolor = None
        try:
            for row in self._rows:
                row.update()
        except Exception:
            pass

    # ── Log helpers ────────────────────────────────────────────────────────

    def _log(self, msg: str):
        """Muestra el mensaje en el panel y lo deja en logs/facret.log."""
        self._activity_log.log(msg)

    def _show(self, msg: str):
        self._activity_log.show(msg)
