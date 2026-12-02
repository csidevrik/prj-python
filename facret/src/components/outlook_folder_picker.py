# =============================
# components/selector_carpetas_outlook.py
# =============================
"""
Ventana flotante para elegir una carpeta de Outlook en un árbol.

- Muestra todas las cuentas y bandejas; abre de entrada el camino hasta la carpeta
  actual (o la Bandeja de entrada si no hay ninguna).
- Carga cada nivel al abrirlo, en un hilo aparte ("Cargando…"), para no congelar la app.
- La búsqueda recorre todas las carpetas la primera vez que se usa.
- Devuelve la ruta corta (Inbox\\…) si está en la Bandeja de entrada principal; si no, la completa.

Uso:
    SelectorCarpetasOutlook(page, ruta_actual, on_elegir=lambda ruta: ...,
                            on_cerrar=lambda: ...).abrir()

`on_elegir(ruta)` se llama al pulsar "Usar carpeta". `on_cerrar()` se llama siempre
al cerrarse (elegir, cancelar o ✕), después de `on_elegir`: sirve para reabrir el
diálogo desde el que se abrió el selector.
"""
import threading
from typing import Callable, Optional

import flet as ft

from components.icono import icono
from components.panel import boton_icono, etiqueta_fui, ventana_flotante
from config.theme import AppTheme as T
from logic.logger import get_logger
from logic.outlook_service import CarpetaNoEncontrada, NodoCarpeta, OutlookService, acortar_ruta

logger = get_logger(__name__)

_ALTO_FILA = 26
_SANGRIA = 14
_PROFUNDIDAD_BUSQUEDA = 8


class SelectorCarpetasOutlook:
    def __init__(self, page: ft.Page, ruta_actual: str, on_elegir: Callable[[str], None],
                 on_cerrar: Optional[Callable[[], None]] = None,
                 servicio: Optional[OutlookService] = None):
        self.page = page
        self._srv = servicio or OutlookService()
        self._ruta_actual = (ruta_actual or "").strip()
        self._on_elegir = on_elegir
        self._on_cerrar = on_cerrar

        self._hijas: dict[Optional[str], list[NodoCarpeta]] = {}   # None = cuentas
        self._abiertas: set[str] = set()
        self._cargando: set[str] = set()
        self._elegida: Optional[NodoCarpeta] = None
        self._bandeja = ""          # ruta completa de la Bandeja de entrada principal
        self._todo_cargado = False
        self._lock = threading.Lock()

        self._filas = ft.Column(spacing=0, scroll=ft.ScrollMode.AUTO, expand=True)
        self._buscar = ft.TextField(
            hint_text="Buscar carpeta…", dense=True, text_size=T.TEXTO, height=34,
            prefix_icon=None, border_color=T.OUTLINE, border_radius=0, content_padding=8,
            on_change=lambda e: self._pintar(),
        )
        self._subtitulo = etiqueta_fui("Conectando con Outlook…")
        self._txt_ruta = ft.Text("—", size=12, font_family=T.FUENTE_NUMEROS, color=T.ON_SURFACE,
                                 selectable=True, expand=True)
        self._btn_usar = ft.FilledButton(
            content=ft.Text("USAR CARPETA", font_family=T.FUENTE_TITULOS, size=14,
                            style=ft.TextStyle(letter_spacing=1.4)),
            style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=0), bgcolor=T.PRIMARY),
            disabled=True,
            on_click=self._usar,
        )
        self._dlg: Optional[ft.AlertDialog] = None

    # ── Abrir y cerrar ────────────────────────────────────────────────────

    def abrir(self):
        cuerpo = ft.Column(
            [ft.Row([icono("search", size=14, color=T.ON_SURFACE_VARIANT),
                     ft.Container(content=self._buscar, expand=True)],
                    spacing=T.ESPACIO_S, vertical_alignment=ft.CrossAxisAlignment.CENTER),
             self._filas],
            spacing=T.ESPACIO_S, expand=True,
        )
        pie = ft.Column(
            [
                ft.Row([etiqueta_fui("Ruta"), self._txt_ruta], spacing=T.ESPACIO_S),
                ft.Row([ft.Container(expand=True),
                        ft.TextButton(content=etiqueta_fui("Cancelar"), on_click=lambda e: self._cerrar()),
                        self._btn_usar]),
            ],
            spacing=T.ESPACIO_S,
        )
        refrescar = boton_icono("refresh", "Volver a leer las carpetas de Outlook", lambda e: self._recargar())
        self._dlg = ventana_flotante(self.page, "Elegir carpeta de Outlook", self._subtitulo,
                                     cuerpo, pie, acciones=[refrescar], on_cerrar=self._despues_de_cerrar)
        self._filas.controls = [self._fila_mensaje("Cargando carpetas…")]
        self.page.open(self._dlg)
        threading.Thread(target=self._carga_inicial, daemon=True).start()

    def _cerrar(self):
        if self._dlg:
            self.page.close(self._dlg)
        self._despues_de_cerrar()

    def _despues_de_cerrar(self):
        if self._on_cerrar:
            self._on_cerrar()

    def _usar(self, e):
        if not self._elegida:
            return
        ruta = acortar_ruta(self._elegida.ruta, self._bandeja) if self._bandeja else self._elegida.ruta
        logger.info("Carpeta de Outlook elegida: %s", ruta)
        self._on_elegir(ruta)
        self._cerrar()

    def _recargar(self):
        with self._lock:
            self._hijas.clear()
            self._abiertas.clear()
            self._todo_cargado = False
        self._filas.controls = [self._fila_mensaje("Cargando carpetas…")]
        self._actualizar(self._filas)
        threading.Thread(target=self._carga_inicial, daemon=True).start()

    # ── Carga (en hilos) ──────────────────────────────────────────────────

    def _carga_inicial(self):
        try:
            cuentas = self._srv.cuentas()
            self._bandeja = self._srv.ruta_completa("Inbox")
            with self._lock:
                self._hijas[None] = cuentas
            objetivo = self._srv.ruta_completa(self._ruta_actual) if self._ruta_actual else self._bandeja
            aviso = self._abrir_camino(objetivo)
            total = len(cuentas)
            self._subtitulo.value = (aviso or f"Outlook · {total} cuenta{'s' if total != 1 else ''}").upper()
        except Exception as ex:
            logger.exception("No se pudo leer el árbol de carpetas de Outlook")
            self._subtitulo.value = "SIN CONEXIÓN CON OUTLOOK"
            self._filas.controls = [self._fila_mensaje(f"No se pudo leer Outlook: {ex}", error=True)]
            self._actualizar(self._subtitulo, self._filas)
            return
        self._pintar()

    def _abrir_camino(self, objetivo: str) -> str:
        """Abre las carpetas desde la cuenta hasta `objetivo` y la deja elegida.
        Si un tramo no existe, abre hasta donde llega y devuelve un aviso."""
        partes = objetivo.strip("\\").split("\\")
        ruta = "\\\\" + partes[0]
        for parte in partes[1:]:
            try:
                hijas = self._cargar(ruta)
            except CarpetaNoEncontrada:
                return "La carpeta actual ya no existe"
            self._abiertas.add(ruta)
            siguiente = next((h for h in hijas if h.nombre.lower() == parte.lower()), None)
            if siguiente is None:
                return f'No existe "{parte}" · elige otra carpeta'
            ruta = siguiente.ruta
        self._elegida = self._buscar_nodo(ruta)
        if self._elegida and self._elegida.tiene_hijas:   # se ven sus subcarpetas sin otro clic
            try:
                self._cargar(ruta)
                self._abiertas.add(ruta)
            except Exception:
                logger.warning("No se pudieron leer las subcarpetas de %s", ruta)
        return ""

    def _cargar(self, ruta: str) -> list[NodoCarpeta]:
        with self._lock:
            if ruta in self._hijas:
                return self._hijas[ruta]
        hijas = self._srv.subcarpetas(ruta)
        with self._lock:
            self._hijas[ruta] = hijas
        return hijas

    def _cargar_en_hilo(self, ruta: str):
        def tarea():
            try:
                self._cargar(ruta)
            except Exception as ex:
                logger.exception("No se pudieron leer las subcarpetas de %s", ruta)
                self._subtitulo.value = f"ERROR AL LEER {ruta.rsplit(chr(92), 1)[-1].upper()}: {ex}"
                self._actualizar(self._subtitulo)
            finally:
                self._cargando.discard(ruta)
                self._pintar()
        self._cargando.add(ruta)
        threading.Thread(target=tarea, daemon=True).start()

    def _cargar_todo(self):
        """Para la búsqueda: recorre todas las carpetas hasta _PROFUNDIDAD_BUSQUEDA niveles."""
        def recorrer(nodos, nivel):
            for n in nodos:
                if n.tiene_hijas and nivel < _PROFUNDIDAD_BUSQUEDA:
                    try:
                        recorrer(self._cargar(n.ruta), nivel + 1)
                    except Exception:
                        logger.warning("No se pudo recorrer %s para la búsqueda", n.ruta)

        def tarea():
            recorrer(self._hijas.get(None, []), 0)
            self._todo_cargado = True
            self._pintar()
        self._todo_cargado = None   # en curso
        threading.Thread(target=tarea, daemon=True).start()

    # ── Pintar ────────────────────────────────────────────────────────────

    def _pintar(self):
        filtro = (self._buscar.value or "").strip().lower()
        if filtro:
            if self._todo_cargado is False:
                self._cargar_todo()
            filas = self._filas_busqueda(filtro)
        else:
            filas = []
            for cuenta in self._hijas.get(None, []):
                self._filas_arbol(cuenta, filas)
        self._filas.controls = filas or [self._fila_mensaje("Sin carpetas")]
        n = self._elegida
        self._txt_ruta.value = (acortar_ruta(n.ruta, self._bandeja) if (n and self._bandeja) else
                                (n.ruta if n else "—"))
        self._btn_usar.disabled = n is None
        self._actualizar(self._subtitulo, self._filas, self._txt_ruta, self._btn_usar)

    def _filas_arbol(self, nodo: NodoCarpeta, filas: list):
        abierta = nodo.ruta in self._abiertas
        filas.append(self._fila(nodo, abierta))
        if not abierta:
            return
        if nodo.ruta in self._cargando or nodo.ruta not in self._hijas:
            filas.append(self._fila_mensaje("Cargando…", nivel=nodo.nivel + 1))
            return
        for h in self._hijas[nodo.ruta]:
            self._filas_arbol(h, filas)

    def _filas_busqueda(self, filtro: str) -> list:
        with self._lock:
            todos = [n for lista in self._hijas.values() for n in lista]
        encontrados = [n for n in todos if filtro in n.nombre.lower()]
        filas = [self._fila(n, False, mostrar_ruta=True) for n in encontrados]
        if self._todo_cargado is None:
            filas.append(self._fila_mensaje("Buscando en todas las carpetas…"))
        elif not filas:
            filas.append(self._fila_mensaje("Ninguna carpeta coincide"))
        return filas

    def _fila(self, nodo: NodoCarpeta, abierta: bool, mostrar_ruta: bool = False) -> ft.Control:
        elegida = self._elegida is not None and self._elegida.ruta == nodo.ruta
        nivel = 0 if mostrar_ruta else nodo.nivel
        if nodo.tiene_hijas and not mostrar_ruta:
            flecha = ft.Container(
                content=icono("chevron-down" if abierta else "chevron-right", size=14, color=T.ON_SURFACE_VARIANT),
                on_click=lambda e, n=nodo: self._alternar(n),
                tooltip="Cerrar" if abierta else "Abrir",
            )
        else:
            flecha = ft.Container(width=14)
        simbolo = "account" if nodo.nivel == 0 else ("folder-opened" if abierta and nodo.tiene_hijas else "folder")
        nombre = nodo.nombre.upper() if nodo.nivel == 0 else nodo.nombre
        texto = [ft.Text(nombre, size=T.TEXTO, color=T.ON_SURFACE, no_wrap=True,
                         weight=ft.FontWeight.W_600 if (elegida or nodo.nivel == 0) else None)]
        if mostrar_ruta:
            padre = acortar_ruta(nodo.ruta.rsplit("\\", 1)[0], self._bandeja) if self._bandeja else ""
            texto.append(ft.Text(padre, size=11, color=T.ON_SURFACE_VARIANT, no_wrap=True,
                                 overflow=ft.TextOverflow.ELLIPSIS, expand=True))
        return ft.Container(
            content=ft.Row(
                [
                    ft.Container(width=_SANGRIA * nivel),
                    flecha,
                    icono(simbolo, size=15, color=T.ACENTO if elegida else T.PRIMARY),
                    ft.Row(texto, spacing=T.ESPACIO_S, expand=True),
                    ft.Text("" if nodo.cantidad is None or nodo.nivel == 0 else str(nodo.cantidad),
                            size=12, font_family=T.FUENTE_NUMEROS,
                            color=T.ACENTO if elegida else T.ON_SURFACE_VARIANT),
                ],
                spacing=6,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            height=_ALTO_FILA,
            padding=ft.padding.only(left=6, right=8),
            bgcolor=ft.Colors.with_opacity(0.08, T.ACENTO) if elegida else None,
            border=ft.border.only(left=ft.BorderSide(3, T.ACENTO if elegida else ft.Colors.TRANSPARENT)),
            on_click=lambda e, n=nodo: self._elegir(n),
            ink=True,
            tooltip=f"{nodo.cantidad} elementos" if nodo.cantidad else None,
        )

    def _fila_mensaje(self, texto: str, nivel: int = 0, error: bool = False) -> ft.Control:
        return ft.Container(
            content=ft.Text(texto, size=12, italic=not error, color=T.ERROR if error else T.ON_SURFACE_VARIANT),
            height=_ALTO_FILA if not error else None,
            padding=ft.padding.only(left=6 + _SANGRIA * nivel + 20),
            alignment=ft.alignment.center_left,
        )

    # ── Interacción ───────────────────────────────────────────────────────

    def _alternar(self, nodo: NodoCarpeta):
        if nodo.ruta in self._abiertas:
            self._abiertas.discard(nodo.ruta)
        else:
            self._abiertas.add(nodo.ruta)
            if nodo.ruta not in self._hijas:
                self._cargar_en_hilo(nodo.ruta)
        self._pintar()

    def _elegir(self, nodo: NodoCarpeta):
        self._elegida = nodo
        if self._buscar.value:          # al elegir desde la búsqueda, se vuelve al árbol abierto ahí
            self._buscar.value = ""
            self._abrir_ancestros(nodo.ruta)
            self._actualizar(self._buscar)
        elif nodo.tiene_hijas and nodo.ruta not in self._abiertas:
            self._abiertas.add(nodo.ruta)
            if nodo.ruta not in self._hijas:
                self._cargar_en_hilo(nodo.ruta)
        self._pintar()

    def _abrir_ancestros(self, ruta: str):
        partes = ruta.strip("\\").split("\\")
        for i in range(1, len(partes)):
            self._abiertas.add("\\\\" + "\\".join(partes[:i]))

    def _buscar_nodo(self, ruta: str) -> Optional[NodoCarpeta]:
        with self._lock:
            for lista in self._hijas.values():
                for n in lista:
                    if n.ruta.lower() == ruta.lower():
                        return n
        return None

    @staticmethod
    def _actualizar(*controles):
        for c in controles:
            try:
                c.update()
            except Exception:
                pass   # todavía no está en pantalla o ya se cerró
