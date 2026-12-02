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

from components.icono import icono
from components.selector_carpetas_outlook import SelectorCarpetasOutlook
from components.panel import (Registro, boton_texto, encabezado_pagina, pagina_dos_columnas,
                              separador_grupo, titulo_grupo, titulo_panel)
from config.theme import AppTheme as T
from logic.config_manager import load_config, save_config
from logic.facs_downloader import COPIA, SALTAR
from logic.logger import get_logger

logger = get_logger(__name__)

_ANCHO_PANEL = 320


def _primer_dia_del_mes() -> date:
    hoy = date.today()
    return date(hoy.year, hoy.month, 1)


def _leer_fecha(texto: str) -> date | None:
    try:
        return date.fromisoformat(texto)
    except (TypeError, ValueError):
        return None


class FacsDownloaderPage:
    def __init__(self, page: ft.Page):
        self.page = page
        cfg = load_config()
        self._carpeta_outlook = cfg.get("carpeta_outlook", "")
        self._remitente = cfg.get("correo_remitente", "")
        self._desde = _leer_fecha(cfg.get("descarga_desde", "")) or _primer_dia_del_mes()
        self._usar_desde = bool(cfg.get("descarga_usar_desde", True))
        self._si_existe = cfg.get("descarga_si_existe", SALTAR)
        self._ultima = cfg.get("ultima_descarga") or {}

        self._registro = Registro(logger)

        # Controles que cambian después de construirse
        self._txt_outlook = ft.Text(size=T.TEXTO, color=T.ON_SURFACE, selectable=True)
        self._txt_remitente = ft.Text(size=T.TEXTO, color=T.ON_SURFACE, selectable=True)
        self._chk_desde = ft.Checkbox(
            label="Solo correos desde", value=self._usar_desde,
            label_style=ft.TextStyle(size=T.TEXTO), on_change=self._on_usar_desde,
        )
        self._btn_fecha = ft.TextButton(on_click=self._abrir_calendario)
        self._radio_existe = ft.RadioGroup(
            value=self._si_existe,
            content=ft.Column(
                [
                    ft.Radio(value=SALTAR, label="Saltar (recomendado)",
                             label_style=ft.TextStyle(size=T.TEXTO)),
                    ft.Radio(value=COPIA, label="Guardar otra copia",
                             label_style=ft.TextStyle(size=T.TEXTO)),
                ],
                spacing=0,
            ),
        )
        self._btn_descargar = ft.FilledButton(
            content=ft.Row(
                [icono("cloud-download", size=16, color=T.ON_PRIMARY),
                 ft.Text("Descargar a la carpeta de trabajo", size=T.TEXTO)],
                spacing=T.ESPACIO_S, tight=True,
            ),
            style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=T.RADIO)),
            on_click=self._descargar,
        )
        self._txt_ultima = ft.Text(size=T.TEXTO_CHICO, color=T.ON_SURFACE_VARIANT)
        self._refrescar_textos(actualizar=False)

    # ── Build ──────────────────────────────────────────────────────────────

    def build(self) -> ft.Control:
        return pagina_dos_columnas(
            encabezado_pagina("cloud-download", "Download FACS",
                              "Descarga facturas ETAPA desde Outlook local"),
            self._build_panel(),
            self._registro.build(),
            ancho_izquierdo=_ANCHO_PANEL,
        )

    def _build_panel(self) -> ft.Control:
        editar = boton_texto("edit", "Editar", self._editar_origen,
                             tooltip="Editar carpeta de Outlook y remitente")
        sangria = ft.padding.only(left=T.ESPACIO_L, right=T.ESPACIO_S, top=T.ESPACIO_XS, bottom=T.ESPACIO_S)

        origen = ft.Container(
            content=ft.Column(
                [
                    self._dato("inbox", "Carpeta de Outlook", self._txt_outlook),
                    self._dato("mail", "Remitente", self._txt_remitente),
                ],
                spacing=T.ESPACIO_XS,
            ),
            padding=sangria,
        )
        que = ft.Container(
            content=ft.Column(
                [
                    ft.Row([self._chk_desde, self._btn_fecha], spacing=0,
                           vertical_alignment=ft.CrossAxisAlignment.CENTER),
                    ft.Text("Si el archivo ya está en la carpeta:", size=T.TEXTO_CHICO,
                            color=T.ON_SURFACE_VARIANT),
                    self._radio_existe,
                ],
                spacing=T.ESPACIO_XS,
            ),
            padding=sangria,
        )
        descargar = ft.Container(
            content=ft.Column(
                [
                    self._btn_descargar,
                    ft.Row([icono("history", size=14, color=T.ON_SURFACE_VARIANT), self._txt_ultima],
                           spacing=T.ESPACIO_S, vertical_alignment=ft.CrossAxisAlignment.START),
                ],
                spacing=T.ESPACIO_S,
            ),
            padding=ft.padding.only(left=T.ESPACIO_L, right=T.ESPACIO_S, top=T.ESPACIO_S, bottom=T.ESPACIO_S),
        )

        return ft.Container(
            content=ft.Column(
                [
                    titulo_panel("cloud-download", "Descarga"),
                    titulo_grupo(1, "Origen", editar),
                    origen,
                    separador_grupo(),
                    titulo_grupo(2, "Qué descargar"),
                    que,
                    separador_grupo(),
                    titulo_grupo(3, "Descargar"),
                    descargar,
                ],
                spacing=0,
                tight=True,
            ),
            **T.get_panel_style(),
        )

    def _dato(self, nombre_icono: str, etiqueta: str, valor: ft.Text) -> ft.Control:
        return ft.Row(
            [
                icono(nombre_icono, size=14, color=T.ON_SURFACE_VARIANT, tooltip=etiqueta),
                ft.Container(content=valor, expand=True),
            ],
            spacing=T.ESPACIO_S,
            vertical_alignment=ft.CrossAxisAlignment.START,
        )

    # ── Textos que dependen del estado ───────────────────────────────────

    def _refrescar_textos(self, actualizar: bool = True):
        self._txt_outlook.value = self._carpeta_outlook or "(sin definir)"
        self._txt_remitente.value = self._remitente or "(sin definir)"
        self._btn_fecha.content = ft.Row(
            [icono("calendar", size=14, color=T.PRIMARY),
             ft.Text(f"{self._desde:%d/%m/%Y}", size=T.TEXTO, color=T.PRIMARY)],
            spacing=T.ESPACIO_XS, tight=True,
        )
        self._btn_fecha.disabled = not self._chk_desde.value
        u = self._ultima
        if u:
            self._txt_ultima.value = (
                f"Última descarga: {u.get('fecha', '?')}\n"
                f"{u.get('correos', 0)} correos · {u.get('descargados', 0)} archivos · "
                f"{u.get('saltados', 0)} ya existían"
            )
        else:
            self._txt_ultima.value = "Aún no hay descargas registradas."
        if actualizar:
            for c in (self._txt_outlook, self._txt_remitente, self._btn_fecha, self._txt_ultima):
                try:
                    c.update()
                except Exception:
                    pass

    # ── Origen ────────────────────────────────────────────────────────────

    def _editar_origen(self, e):
        tf_outlook = ft.TextField(label="Carpeta de Outlook", value=self._carpeta_outlook,
                                  hint_text="Ej: Inbox\\CONTRACT\\ETAPA\\FACS\\TELECOM", text_size=T.TEXTO,
                                  dense=True, expand=True)

        def carpeta_elegida(ruta: str):
            tf_outlook.value = ruta

        def abrir_selector(e):
            # Flet cierra los dos diálogos al cerrar el de arriba: por eso Origen se cierra
            # aquí y se vuelve a abrir cuando el selector termina (eligiendo o cancelando).
            self.page.close(dlg)
            SelectorCarpetasOutlook(self.page, tf_outlook.value, carpeta_elegida,
                                    on_cerrar=reabrir_origen).abrir()

        def reabrir_origen():
            # Pausa corta: si Origen se reabre mientras el selector todavía se está
            # cerrando, Flet deja la página de fondo en negro.
            threading.Timer(0.35, lambda: self.page.open(dlg)).start()

        elegir = boton_texto("folder-opened", "Elegir…", abrir_selector,
                             tooltip="Elegir la carpeta en el árbol de Outlook")
        tf_remitente = ft.TextField(label="Correo del remitente", value=self._remitente,
                                    hint_text="Ej: info@comunicados-etapa.com", text_size=T.TEXTO, dense=True)

        def cerrar(guardar: bool):
            self.page.close(dlg)
            if not guardar:
                return
            self._carpeta_outlook = tf_outlook.value.strip()
            self._remitente = tf_remitente.value.strip()
            self._guardar({"carpeta_outlook": self._carpeta_outlook, "correo_remitente": self._remitente})
            self._refrescar_textos()
            self._log("Origen guardado: "
                      f"{self._carpeta_outlook or '(sin carpeta)'} - {self._remitente or '(sin remitente)'}")

        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Text("Origen de la descarga", size=T.TEXTO_TITULO, weight=ft.FontWeight.W_600),
            content=ft.Column(
                [ft.Row([tf_outlook, elegir], spacing=T.ESPACIO_S,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER),
                 tf_remitente],
                spacing=T.ESPACIO_M, tight=True, width=480,
            ),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda e: cerrar(False)),
                ft.FilledButton("Guardar", on_click=lambda e: cerrar(True)),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
            shape=ft.RoundedRectangleBorder(radius=T.RADIO * 2),
        )
        self.page.open(dlg)

    # ── Qué descargar ─────────────────────────────────────────────────────

    def _on_usar_desde(self, e):
        self._refrescar_textos()

    def _abrir_calendario(self, e):
        def elegir(ev):
            valor = ev.control.value
            if valor:
                self._desde = date(valor.year, valor.month, valor.day)
                self._refrescar_textos()

        self.page.open(ft.DatePicker(
            value=datetime(self._desde.year, self._desde.month, self._desde.day),
            first_date=datetime(2020, 1, 1),
            last_date=datetime.now(),
            help_text="Descargar correos recibidos desde",
            on_change=elegir,
        ))

    # ── Descargar ─────────────────────────────────────────────────────────

    def _descargar(self, e):
        carpeta = load_config().get("carpeta_trabajo", "").strip()
        if not carpeta:
            self._log("Error: Selecciona una carpeta de trabajo desde el panel superior.")
            return
        if not self._carpeta_outlook or not self._remitente:
            self._log("Error: Define la carpeta de Outlook y el remitente con el lápiz de Origen.")
            return

        desde = self._desde if self._chk_desde.value else None
        si_existe = self._radio_existe.value or SALTAR
        self._guardar({
            "descarga_desde": self._desde.isoformat(),
            "descarga_usar_desde": bool(self._chk_desde.value),
            "descarga_si_existe": si_existe,
        })
        self._btn_descargar.disabled = True
        self._btn_descargar.update()
        threading.Thread(target=self._hacer_descarga, args=(carpeta, desde, si_existe), daemon=True).start()

    def _hacer_descarga(self, carpeta: str, desde: date | None, si_existe: str):
        import pythoncom
        pythoncom.CoInitialize()
        try:
            from logic.facs_downloader import DescargadorFacturas
            descargador = DescargadorFacturas(log_callback=self._log)
            r = descargador.descargar_facturas_etapa(
                carpeta_outlook=self._carpeta_outlook,
                carpeta_guardar=carpeta,
                correo_remitente=self._remitente,
                desde=desde,
                si_existe=si_existe,
            )
            self._ultima = {
                "fecha": datetime.now().strftime("%d/%m/%Y %H:%M"),
                "correos": r.correos,
                "descargados": r.descargados,
                "saltados": r.saltados,
            }
            self._guardar({"ultima_descarga": self._ultima})
            self._refrescar_textos()
        except Exception as ex:
            logger.exception("Falló la descarga de facturas desde Outlook")
            self._registro.mostrar(f"Error: {ex}")
        finally:
            pythoncom.CoUninitialize()
            self._btn_descargar.disabled = False
            try:
                self._btn_descargar.update()
            except Exception:
                pass

    # ── Utilidades ────────────────────────────────────────────────────────

    def _guardar(self, cambios: dict):
        """Guarda solo estas claves, conservando el resto de la configuración."""
        config = load_config()
        config.update(cambios)
        save_config(config)

    def _log(self, msg: str):
        """Muestra el mensaje en el panel y lo deja en logs/facret.log."""
        self._registro.log(msg)
