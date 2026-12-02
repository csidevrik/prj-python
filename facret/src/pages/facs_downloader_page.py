# =============================
# pages/facs_downloader_page.py
# =============================
"""
Download FACS: baja los adjuntos XML/PDF de las facturas de ETAPA desde Outlook
a la carpeta de trabajo, en tres pasos: Origen, Qué descargar y Descargar.
"""
import threading
from datetime import date, datetime

import flet as ft

from components.icon import icon
from components.outlook_folder_picker import OutlookFolderPicker
from components.panel import (ActivityLog, text_button, page_header, two_column_page,
                              group_separator, group_title, panel_title)
from config.theme import AppTheme as T
from logic.config_manager import load_config, save_config
from logic.facs_downloader import COPY, SKIP
from logic.logger import get_logger

logger = get_logger(__name__)

_PANEL_WIDTH = 320


def _first_day_of_month() -> date:
    today = date.today()
    return date(today.year, today.month, 1)


def _parse_date(text: str) -> date | None:
    try:
        return date.fromisoformat(text)
    except (TypeError, ValueError):
        return None


class FacsDownloaderPage:
    def __init__(self, page: ft.Page):
        self.page = page
        cfg = load_config()
        self._outlook_folder = cfg.get("carpeta_outlook", "")
        self._sender = cfg.get("correo_remitente", "")
        self._since = _parse_date(cfg.get("descarga_desde", "")) or _first_day_of_month()
        self._use_since = bool(cfg.get("descarga_usar_desde", True))
        self._if_exists = cfg.get("descarga_si_existe", SKIP)
        self._last_download = cfg.get("ultima_descarga") or {}

        self._activity_log = ActivityLog(logger)

        # Controles que cambian después de construirse
        self._outlook_text = ft.Text(size=T.TEXT, color=T.ON_SURFACE, selectable=True)
        self._sender_text = ft.Text(size=T.TEXT, color=T.ON_SURFACE, selectable=True)
        self._since_checkbox = ft.Checkbox(
            label="Solo correos desde", value=self._use_since,
            label_style=ft.TextStyle(size=T.TEXT), on_change=self._on_use_since,
        )
        self._date_button = ft.TextButton(on_click=self._open_calendar)
        self._if_exists_radio = ft.RadioGroup(
            value=self._if_exists,
            content=ft.Column(
                [
                    ft.Radio(value=SKIP, label="Saltar (recomendado)",
                             label_style=ft.TextStyle(size=T.TEXT)),
                    ft.Radio(value=COPY, label="Guardar otra copia",
                             label_style=ft.TextStyle(size=T.TEXT)),
                ],
                spacing=0,
            ),
        )
        self._download_button = ft.FilledButton(
            content=ft.Row(
                [icon("cloud-download", size=16, color=T.ON_PRIMARY),
                 ft.Text("Descargar a la carpeta de trabajo", size=T.TEXT)],
                spacing=T.SPACE_S, tight=True,
            ),
            style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=T.RADIUS)),
            on_click=self._download,
        )
        self._last_text = ft.Text(size=T.TEXT_SMALL, color=T.ON_SURFACE_VARIANT)
        self._refresh_texts(refresh=False)

    # ── Build ──────────────────────────────────────────────────────────────

    def build(self) -> ft.Control:
        return two_column_page(
            page_header("cloud-download", "Download FACS",
                              "Descarga facturas ETAPA desde Outlook local"),
            self._build_panel(),
            self._activity_log.build(),
            left_width=_PANEL_WIDTH,
        )

    def _build_panel(self) -> ft.Control:
        edit_button = text_button("edit", "Editar", self._edit_source,
                             tooltip="Editar carpeta de Outlook y remitente")
        indent = ft.padding.only(left=T.SPACE_L, right=T.SPACE_S, top=T.SPACE_XS, bottom=T.SPACE_S)

        source = ft.Container(
            content=ft.Column(
                [
                    self._info_row("inbox", "Carpeta de Outlook", self._outlook_text),
                    self._info_row("mail", "Remitente", self._sender_text),
                ],
                spacing=T.SPACE_XS,
            ),
            padding=indent,
        )
        what = ft.Container(
            content=ft.Column(
                [
                    ft.Row([self._since_checkbox, self._date_button], spacing=0,
                           vertical_alignment=ft.CrossAxisAlignment.CENTER),
                    ft.Text("Si el archivo ya está en la carpeta:", size=T.TEXT_SMALL,
                            color=T.ON_SURFACE_VARIANT),
                    self._if_exists_radio,
                ],
                spacing=T.SPACE_XS,
            ),
            padding=indent,
        )
        download = ft.Container(
            content=ft.Column(
                [
                    self._download_button,
                    ft.Row([icon("history", size=14, color=T.ON_SURFACE_VARIANT), self._last_text],
                           spacing=T.SPACE_S, vertical_alignment=ft.CrossAxisAlignment.START),
                ],
                spacing=T.SPACE_S,
            ),
            padding=ft.padding.only(left=T.SPACE_L, right=T.SPACE_S, top=T.SPACE_S, bottom=T.SPACE_S),
        )

        return ft.Container(
            content=ft.Column(
                [
                    panel_title("cloud-download", "Descarga"),
                    group_title(1, "Origen", edit_button),
                    source,
                    group_separator(),
                    group_title(2, "Qué descargar"),
                    what,
                    group_separator(),
                    group_title(3, "Descargar"),
                    download,
                ],
                spacing=0,
                tight=True,
            ),
            **T.get_panel_style(),
        )

    def _info_row(self, icon_name: str, label: str, value: ft.Text) -> ft.Control:
        return ft.Row(
            [
                icon(icon_name, size=14, color=T.ON_SURFACE_VARIANT, tooltip=label),
                ft.Container(content=value, expand=True),
            ],
            spacing=T.SPACE_S,
            vertical_alignment=ft.CrossAxisAlignment.START,
        )

    # ── Textos que dependen del estado ───────────────────────────────────

    def _refresh_texts(self, refresh: bool = True):
        self._outlook_text.value = self._outlook_folder or "(sin definir)"
        self._sender_text.value = self._sender or "(sin definir)"
        self._date_button.content = ft.Row(
            [icon("calendar", size=14, color=T.PRIMARY),
             ft.Text(f"{self._since:%d/%m/%Y}", size=T.TEXT, color=T.PRIMARY)],
            spacing=T.SPACE_XS, tight=True,
        )
        self._date_button.disabled = not self._since_checkbox.value
        u = self._last_download
        if u:
            self._last_text.value = (
                f"Última descarga: {u.get('fecha', '?')}\n"
                f"{u.get('correos', 0)} correos · {u.get('descargados', 0)} archivos · "
                f"{u.get('saltados', 0)} ya existían"
            )
        else:
            self._last_text.value = "Aún no hay descargas registradas."
        if refresh:
            for c in (self._outlook_text, self._sender_text, self._date_button, self._last_text):
                try:
                    c.update()
                except Exception:
                    pass

    # ── Origen ────────────────────────────────────────────────────────────

    def _edit_source(self, e):
        tf_outlook = ft.TextField(label="Carpeta de Outlook", value=self._outlook_folder,
                                  hint_text="Ej: Inbox\\CONTRACT\\ETAPA\\FACS\\TELECOM", text_size=T.TEXT,
                                  dense=True, expand=True)

        def on_folder_selected(path: str):
            tf_outlook.value = path

        def open_picker(e):
            # Flet cierra los dos diálogos al cerrar el de arriba: por eso Origen se cierra
            # aquí y se vuelve a abrir cuando el selector termina (eligiendo o cancelando).
            self.page.close(dlg)
            OutlookFolderPicker(self.page, tf_outlook.value, on_folder_selected,
                                    on_close=reopen_source).open()

        def reopen_source():
            # Pausa corta: si Origen se reabre mientras el selector todavía se está
            # cerrando, Flet deja la página de fondo en negro.
            threading.Timer(0.35, lambda: self.page.open(dlg)).start()

        pick = text_button("folder-opened", "Elegir…", open_picker,
                             tooltip="Elegir la carpeta en el árbol de Outlook")
        tf_sender = ft.TextField(label="Correo del remitente", value=self._sender,
                                    hint_text="Ej: info@comunicados-etapa.com", text_size=T.TEXT, dense=True)

        def close(save: bool):
            self.page.close(dlg)
            if not save:
                return
            self._outlook_folder = tf_outlook.value.strip()
            self._sender = tf_sender.value.strip()
            self._save({"carpeta_outlook": self._outlook_folder, "correo_remitente": self._sender})
            self._refresh_texts()
            self._log("Origen guardado: "
                      f"{self._outlook_folder or '(sin carpeta)'} - {self._sender or '(sin remitente)'}")

        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Text("Origen de la descarga", size=T.TEXT_TITLE, weight=ft.FontWeight.W_600),
            content=ft.Column(
                [ft.Row([tf_outlook, pick], spacing=T.SPACE_S,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER),
                 tf_sender],
                spacing=T.SPACE_M, tight=True, width=480,
            ),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda e: close(False)),
                ft.FilledButton("Guardar", on_click=lambda e: close(True)),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
            shape=ft.RoundedRectangleBorder(radius=T.RADIUS * 2),
        )
        self.page.open(dlg)

    # ── Qué descargar ─────────────────────────────────────────────────────

    def _on_use_since(self, e):
        self._refresh_texts()

    def _open_calendar(self, e):
        def pick(ev):
            value = ev.control.value
            if value:
                self._since = date(value.year, value.month, value.day)
                self._refresh_texts()

        self.page.open(ft.DatePicker(
            value=datetime(self._since.year, self._since.month, self._since.day),
            first_date=datetime(2020, 1, 1),
            last_date=datetime.now(),
            help_text="Descargar correos recibidos desde",
            on_change=pick,
        ))

    # ── Descargar ─────────────────────────────────────────────────────────

    def _download(self, e):
        folder = load_config().get("carpeta_trabajo", "").strip()
        if not folder:
            self._log("Error: Selecciona una carpeta de trabajo desde el panel superior.")
            return
        if not self._outlook_folder or not self._sender:
            self._log("Error: Define la carpeta de Outlook y el remitente con el lápiz de Origen.")
            return

        since = self._since if self._since_checkbox.value else None
        if_exists = self._if_exists_radio.value or SKIP
        self._save({
            "descarga_desde": self._since.isoformat(),
            "descarga_usar_desde": bool(self._since_checkbox.value),
            "descarga_si_existe": if_exists,
        })
        self._download_button.disabled = True
        self._download_button.update()
        threading.Thread(target=self._run_download, args=(folder, since, if_exists), daemon=True).start()

    def _run_download(self, folder: str, since: date | None, if_exists: str):
        import pythoncom
        pythoncom.CoInitialize()
        try:
            from logic.facs_downloader import DescargadorFacturas
            downloader = DescargadorFacturas(log_callback=self._log)
            r = downloader.descargar_facturas_etapa(
                carpeta_outlook=self._outlook_folder,
                carpeta_guardar=folder,
                correo_remitente=self._sender,
                since=since,
                if_exists=if_exists,
            )
            self._last_download = {
                "fecha": datetime.now().strftime("%d/%m/%Y %H:%M"),
                "correos": r.emails,
                "descargados": r.downloaded,
                "saltados": r.skipped,
            }
            self._save({"ultima_descarga": self._last_download})
            self._refresh_texts()
        except Exception as ex:
            logger.exception("Falló la descarga de facturas desde Outlook")
            self._activity_log.show(f"Error: {ex}")
        finally:
            pythoncom.CoUninitialize()
            self._download_button.disabled = False
            try:
                self._download_button.update()
            except Exception:
                pass

    # ── Utilidades ────────────────────────────────────────────────────────

    def _save(self, changes: dict):
        """Guarda solo estas claves, conservando el resto de la configuración."""
        config = load_config()
        config.update(changes)
        save_config(config)

    def _log(self, msg: str):
        """Muestra el mensaje en el panel y lo deja en logs/facret.log."""
        self._activity_log.log(msg)
