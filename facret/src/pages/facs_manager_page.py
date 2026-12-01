# =============================
# pages/facs_manager_page.py
# =============================
import flet as ft
import threading
from datetime import datetime
from config.theme import AppTheme as T
from components.icono import icono
from logic import facs_manager as fm
from logic.config_manager import load_config
from logic.logger import get_logger

logger = get_logger(__name__)


# ── Definición de acciones ─────────────────────────────────────────────────────
# Para agregar una acción nueva: añade un dict aquí.
#   grupo     → paso del trabajo en que aparece (ver GRUPOS)
#   icon      → nombre del ícono en components/icono.py (Codicons)
#   peligrosa → True si borra o renombra archivos: pide confirmación antes de ejecutar
GRUPOS = ["Revisar", "Limpiar", "Renombrar", "Procesar"]

ACTIONS = [
    {
        "key":   "firefox",
        "grupo": "Revisar",
        "label": "Ver PDFs en Firefox",
        "desc":  "Abre todos los PDFs de la carpeta en Firefox, ordenados por fecha de modificación.",
        "icon":  "file-pdf",
        "fn":    lambda folder, log: fm.open_pdf_with_firefox(folder, log),
    },
    {
        "key":   "chrome",
        "grupo": "Revisar",
        "label": "Ver PDFs en Chrome",
        "desc":  "Abre todos los PDFs de la carpeta en Chrome, ordenados por fecha de modificación.",
        "icon":  "file-pdf",
        "fn":    lambda folder, log: fm.open_pdf_with_chrome(folder, log),
    },
    {
        "key":   "dupes",
        "grupo": "Limpiar",
        "label": "Eliminar duplicados",
        "desc":  "Detecta y elimina archivos duplicados por hash SHA-256. Conserva el más antiguo.",
        "icon":  "trash",
        "peligrosa": True,
        "fn":    lambda folder, log: fm.remove_duplicate_files(folder, log),
    },
    {
        "key":   "prefix",
        "grupo": "Limpiar",
        "label": 'Quitar prefijo "RIDE_"',
        "desc":  'Renombra todos los PDFs quitando el prefijo "RIDE_" del nombre.',
        "icon":  "whole-word",
        "peligrosa": True,
        "fn":    lambda folder, log: fm.remove_prefix_files_pdf(folder, "RIDE_", log),
    },
    {
        "key":   "rename",
        "grupo": "Renombrar",
        "label": "Renombrar con XML",
        "desc":  "Renombra pares XML+PDF usando los atributos del XML (estab, ptoEmi, secuencial, instalación).",
        "icon":  "rename",
        "peligrosa": True,
        "fn":    lambda folder, log: fm.rename_files_with_attributes(folder, log),
    },
    {
        "key":   "rename_no_prefix",
        "grupo": "Renombrar",
        "label": "Renombrar sin prefijo FAC",
        "desc":  "Renombra facturas solo con el número compuesto para sistema interno: 001003001234",
        "icon":  "symbol-numeric",
        "peligrosa": True,
        "fn":    lambda folder, log: fm.rename_files_without_prefix(folder, log),
    },
    {
        "key":   "proc_fac",
        "grupo": "Procesar",
        "label": "Procesar documentos XML",
        "desc":  "Detecta y procesa facturas + notas de crédito de ETAPA EP. Genera JSON + CSV ordenados por código.",
        "icon":  "file-code",
        "fn":    lambda folder, log: fm.process_all_xml_documents(folder, log),
    },
    {
        "key":   "proc_ret",
        "grupo": "Procesar",
        "label": "Procesar retenciones XML",
        "desc":  "Limpia y procesa XMLs de retenciones. Genera retenciones.json + retenciones.csv.",
        "icon":  "file-text",
        "fn":    lambda folder, log: fm.process_all_xml_rets(folder, log),
    },
]

_ANCHO_ACCIONES = 300


class FacsManagerPage:
    def __init__(self, page: ft.Page):
        self.page = page
        self._running = False
        self._filas: list[ft.Container] = []   # filas de acciones, para desactivarlas

        # ── Log ────────────────────────────────────────────────────────────
        self._log_col = ft.Column(
            controls=[],
            scroll=ft.ScrollMode.AUTO,
            spacing=2,
            expand=True,
            auto_scroll=True,
        )

    # ── Build ──────────────────────────────────────────────────────────────

    def build(self) -> ft.Control:
        return ft.Container(
            content=ft.Column(
                [
                    self._build_header(),
                    ft.Divider(height=1, color=T.OUTLINE),
                    ft.Container(
                        content=ft.Row(
                            [
                                # La columna mantiene el panel de acciones con su alto natural.
                                ft.Column([self._build_actions_panel()], width=_ANCHO_ACCIONES),
                                self._build_log_panel(),
                            ],
                            spacing=T.ESPACIO_M,
                            vertical_alignment=ft.CrossAxisAlignment.STRETCH,
                            expand=True,
                        ),
                        expand=True,
                        padding=T.ESPACIO_M,
                    ),
                ],
                spacing=0,
                expand=True,
            ),
            expand=True,
            bgcolor=T.SURFACE_VARIANT,
        )

    # ── Header ─────────────────────────────────────────────────────────────

    def _build_header(self):
        return ft.Container(
            content=ft.Row(
                [
                    icono("folder-library", size=18, color=T.PRIMARY),
                    ft.Text("Gestión FACS", size=T.TEXTO_TITULO, weight=ft.FontWeight.W_600, color=T.ON_SURFACE),
                    ft.Text(
                        "Procesamiento de facturas y retenciones XML del SRI Ecuador",
                        size=T.TEXTO_CHICO,
                        color=T.ON_SURFACE_VARIANT,
                    ),
                ],
                spacing=T.ESPACIO_S,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            padding=ft.padding.symmetric(horizontal=T.ESPACIO_L, vertical=T.ESPACIO_M),
            bgcolor=T.SURFACE,
        )

    # ── Acciones ───────────────────────────────────────────────────────────

    def _build_actions_panel(self):
        controles = [self._titulo_panel("play-circle", "Acciones")]
        for n, grupo in enumerate(GRUPOS, start=1):
            if n > 1:
                controles.append(ft.Divider(height=1, thickness=1, color=T.OUTLINE_VARIANT))
            controles.append(self._titulo_grupo(n, grupo))
            for action in ACTIONS:
                if action["grupo"] == grupo:
                    fila = self._build_action_row(action)
                    self._filas.append(fila)
                    controles.append(fila)

        return ft.Container(
            content=ft.Column(controles, spacing=0, tight=True),
            **T.get_panel_style(),
            padding=ft.padding.only(bottom=T.ESPACIO_XS),
        )

    def _titulo_grupo(self, numero: int, nombre: str) -> ft.Container:
        """Franja de grupo: número en círculo + nombre en mayúsculas, sobre fondo suave."""
        circulo = ft.Container(
            content=ft.Text(str(numero), size=10, weight=ft.FontWeight.W_700, color=T.ON_PRIMARY),
            width=16,
            height=16,
            border_radius=8,
            bgcolor=T.PRIMARY,
            alignment=ft.alignment.center,
        )
        return ft.Container(
            content=ft.Row(
                [
                    circulo,
                    ft.Text(nombre.upper(), size=T.TEXTO_CHICO, weight=ft.FontWeight.W_700,
                            color=T.PRIMARY),
                ],
                spacing=T.ESPACIO_S,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            height=26,
            bgcolor=T.SURFACE_VARIANT,
            padding=ft.padding.symmetric(horizontal=T.ESPACIO_M),
        )

    def _build_action_row(self, action: dict) -> ft.Container:
        def on_hover(e):
            e.control.bgcolor = T.SECONDARY_CONTAINER if e.data == "true" else None
            e.control.update()

        tooltip = action["desc"]
        if action.get("peligrosa"):
            tooltip += "\nPide confirmación antes de ejecutar."
        return ft.Container(
            content=ft.Row(
                [
                    icono(action["icon"], size=16, color=T.PRIMARY),
                    ft.Text(action["label"], size=T.TEXTO, color=T.ON_SURFACE, expand=True),
                ],
                spacing=T.ESPACIO_S,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            height=T.ALTO_FILA,
            margin=ft.margin.symmetric(horizontal=T.ESPACIO_XS),
            padding=ft.padding.only(left=T.ESPACIO_L, right=T.ESPACIO_S),
            border_radius=T.RADIO,
            tooltip=tooltip,
            on_hover=on_hover,
            on_click=lambda e, a=action: self._pedir_ejecucion(a),
            ink=True,
        )

    def _titulo_panel(self, nombre_icono: str, texto, extra: ft.Control | None = None) -> ft.Control:
        """Encabezado común de los paneles: ícono + título (+ botón) y una línea."""
        fila = [
            icono(nombre_icono, size=16, color=T.ON_SURFACE_VARIANT),
            ft.Text(texto, size=T.TEXTO, weight=ft.FontWeight.W_600, color=T.ON_SURFACE),
            ft.Container(expand=True),
        ]
        if extra:
            fila.append(extra)
        return ft.Column(
            [
                ft.Container(
                    content=ft.Row(fila, spacing=T.ESPACIO_S, vertical_alignment=ft.CrossAxisAlignment.CENTER),
                    height=36,
                    padding=ft.padding.symmetric(horizontal=T.ESPACIO_S),
                ),
                ft.Divider(height=1, color=T.OUTLINE),
            ],
            spacing=0,
        )

    # ── Log panel ──────────────────────────────────────────────────────────

    def _build_log_panel(self):
        limpiar = ft.IconButton(
            content=icono("clear-all", size=16, color=T.ON_SURFACE_VARIANT),
            tooltip="Limpiar registro",
            on_click=self._clear_log,
        )
        return ft.Container(
            content=ft.Column(
                [
                    self._titulo_panel("terminal", "Registro de actividad", limpiar),
                    ft.Container(
                        content=self._log_col,
                        padding=T.ESPACIO_S,
                        expand=True,
                    ),
                ],
                spacing=0,
                expand=True,
            ),
            **T.get_panel_style(),
            padding=ft.padding.symmetric(horizontal=T.ESPACIO_XS),
            expand=True,
        )

    # ── Action execution ───────────────────────────────────────────────────

    def _pedir_ejecucion(self, action: dict):
        folder = load_config().get("carpeta_trabajo", "").strip()
        if not folder:
            self._log("Selecciona una carpeta de trabajo desde el panel superior.")
            return
        if self._running:
            self._log("Hay una accion en curso. Espera a que termine.")
            return
        if not action.get("peligrosa"):
            self._run_action(action, folder)
            return

        def cerrar(e, ejecutar: bool):
            self.page.close(dlg)
            if ejecutar:
                self._run_action(action, folder)

        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Text(f"¿{action['label']}?", size=T.TEXTO_TITULO, weight=ft.FontWeight.W_600),
            content=ft.Column(
                [
                    ft.Text(action["desc"], size=T.TEXTO),
                    ft.Text("Carpeta:", size=T.TEXTO_CHICO, color=T.ON_SURFACE_VARIANT),
                    ft.Text(folder, size=T.TEXTO, weight=ft.FontWeight.W_600, selectable=True),
                ],
                spacing=T.ESPACIO_S,
                tight=True,
                width=420,
            ),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda e: cerrar(e, False)),
                ft.FilledButton("Sí, ejecutar", on_click=lambda e: cerrar(e, True)),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
            shape=ft.RoundedRectangleBorder(radius=T.RADIO * 2),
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
            self._mostrar(f"Error: {ex}")
        finally:
            self._set_running(False)

    def _set_running(self, valor: bool):
        """Mientras una acción corre, las demás se ven apagadas y no responden."""
        self._running = valor
        for fila in self._filas:
            fila.disabled = valor
            fila.opacity = 0.45 if valor else 1
            fila.bgcolor = None
        try:
            for fila in self._filas:
                fila.update()
        except Exception:
            pass

    # ── Log helpers ────────────────────────────────────────────────────────

    def _log(self, msg: str):
        """Muestra el mensaje en el panel y lo deja en logs/facret.log."""
        nivel_error = msg.lstrip().startswith("Error")
        (logger.error if nivel_error else logger.info)(msg)
        self._mostrar(msg)

    def _mostrar(self, msg: str):
        color = T.ERROR if msg.lstrip().startswith("Error") else T.ON_SURFACE
        self._log_col.controls.append(
            ft.Row(
                [
                    ft.Text(datetime.now().strftime("%H:%M:%S"), size=12, color=T.ON_SURFACE_VARIANT,
                            font_family="Consolas"),
                    ft.Text(msg, size=12, color=color, selectable=True, expand=True),
                ],
                spacing=T.ESPACIO_S,
                vertical_alignment=ft.CrossAxisAlignment.START,
            )
        )
        try:
            self._log_col.update()
        except Exception:
            pass

    def _clear_log(self, e):
        self._log_col.controls.clear()
        self._log_col.update()
