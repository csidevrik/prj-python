# =============================
# components/panel.py
# =============================
"""
Piezas del estilo compacto que comparten las páginas de trabajo
(Gestión FACS, Download FACS):

- titulo_panel(): encabezado de un panel (ícono + título + botón opcional) y una línea.
- titulo_grupo(): franja de un paso (número en círculo + nombre) con botón opcional.
- Registro: panel "Registro de actividad" con hora en cada línea; escribe también en logs/facret.log.
"""
import logging
from datetime import datetime

import flet as ft

from components.icono import icono
from config.theme import AppTheme as T


def encabezado_pagina(nombre_icono: str, titulo: str, subtitulo: str) -> ft.Container:
    """Barra de título de una página: ícono + título + subtítulo en una sola línea."""
    return ft.Container(
        content=ft.Row(
            [
                icono(nombre_icono, size=18, color=T.PRIMARY),
                ft.Text(titulo, size=T.TEXTO_TITULO, weight=ft.FontWeight.W_600, color=T.ON_SURFACE),
                ft.Text(subtitulo, size=T.TEXTO_CHICO, color=T.ON_SURFACE_VARIANT),
            ],
            spacing=T.ESPACIO_S,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        padding=ft.padding.symmetric(horizontal=T.ESPACIO_L, vertical=T.ESPACIO_M),
        bgcolor=T.SURFACE,
    )


def pagina_dos_columnas(encabezado: ft.Control, panel_izquierdo: ft.Control, panel_derecho: ft.Control,
                        ancho_izquierdo: int = 300) -> ft.Container:
    """Estructura común: encabezado arriba; panel de trabajo a la izquierda con su alto
    natural y el panel derecho (registro) con todo el alto disponible."""
    return ft.Container(
        content=ft.Column(
            [
                encabezado,
                ft.Divider(height=1, color=T.OUTLINE),
                ft.Container(
                    content=ft.Row(
                        [
                            ft.Column([panel_izquierdo], width=ancho_izquierdo, scroll=ft.ScrollMode.AUTO),
                            panel_derecho,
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


def titulo_panel(nombre_icono: str, texto: str, extra: ft.Control | None = None) -> ft.Control:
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


def titulo_grupo(numero: int, nombre: str, extra: ft.Control | None = None) -> ft.Container:
    """Franja de un paso: número en círculo + nombre en mayúsculas, sobre fondo suave."""
    circulo = ft.Container(
        content=ft.Text(str(numero), size=10, weight=ft.FontWeight.W_700, color=T.ON_PRIMARY),
        width=16,
        height=16,
        border_radius=8,
        bgcolor=T.PRIMARY,
        alignment=ft.alignment.center,
    )
    fila = [
        circulo,
        ft.Text(nombre.upper(), size=T.TEXTO_CHICO, weight=ft.FontWeight.W_700, color=T.PRIMARY),
    ]
    if extra:
        fila += [ft.Container(expand=True), extra]
    return ft.Container(
        content=ft.Row(fila, spacing=T.ESPACIO_S, vertical_alignment=ft.CrossAxisAlignment.CENTER),
        height=26,
        bgcolor=T.SURFACE_VARIANT,
        padding=ft.padding.only(left=T.ESPACIO_M, right=T.ESPACIO_XS),
    )


def boton_icono(nombre_icono: str, tooltip: str, on_click) -> ft.IconButton:
    """Botón de solo ícono: 16 px en color de texto, fondo suave al pasar el ratón y tooltip."""
    return ft.IconButton(
        content=icono(nombre_icono, size=16, color=T.ON_SURFACE),
        tooltip=tooltip,
        on_click=on_click,
        hover_color=T.SECONDARY_CONTAINER,
        style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=T.RADIO), padding=6),
    )


def boton_texto(nombre_icono: str, texto: str, on_click, tooltip: str | None = None) -> ft.OutlinedButton:
    """Botón chico con ícono + palabra y borde fino: para la acción principal de una sección."""
    return ft.OutlinedButton(
        content=ft.Row(
            [icono(nombre_icono, size=14, color=T.PRIMARY),
             ft.Text(texto, size=T.TEXTO_CHICO, weight=ft.FontWeight.W_600, color=T.PRIMARY)],
            spacing=T.ESPACIO_XS,
            tight=True,
        ),
        tooltip=tooltip,
        on_click=on_click,
        height=22,
        style=ft.ButtonStyle(
            shape=ft.RoundedRectangleBorder(radius=T.RADIO),
            padding=ft.padding.symmetric(horizontal=T.ESPACIO_S),
            side=ft.BorderSide(1, T.PRIMARY),
            bgcolor=T.SURFACE,
            overlay_color=T.SECONDARY_CONTAINER,
        ),
    )


def titulo_fui(texto: str, size: int = 17, color: str | None = None) -> ft.Text:
    """Título condensado en mayúsculas con letras separadas (rasgo FUI)."""
    return ft.Text(texto.upper(), font_family=T.FUENTE_TITULOS, size=size, color=color or T.ON_SURFACE,
                   style=ft.TextStyle(letter_spacing=1.6))


def etiqueta_fui(texto: str, color: str | None = None) -> ft.Text:
    """Etiqueta chica condensada en mayúsculas (RUTA, CANCELAR, subtítulos)."""
    return ft.Text(texto.upper(), font_family=T.FUENTE_TITULOS, size=12,
                   color=color or T.ON_SURFACE_VARIANT, style=ft.TextStyle(letter_spacing=1.2))


def _esquinas(color: str, largo: int = 14, grosor: float = 1.5) -> list[ft.Control]:
    """Cuatro esquinas en L para enmarcar una ventana flotante."""
    lado = ft.BorderSide(grosor, color)

    def esquina(bordes, **pos):
        return ft.Container(width=largo, height=largo, border=ft.Border(**{b: lado for b in bordes}), **pos)

    return [esquina(("left", "top"), left=0, top=0), esquina(("right", "top"), right=0, top=0),
            esquina(("left", "bottom"), left=0, bottom=0), esquina(("right", "bottom"), right=0, bottom=0)]


def ventana_flotante(page: ft.Page, titulo: str, subtitulo: ft.Control | str, cuerpo: ft.Control,
                     pie: ft.Control, acciones: list[ft.Control] | None = None,
                     ancho: int = 470, alto: int = 540, on_cerrar=None) -> ft.AlertDialog:
    """Ventana flotante con rasgos FUI: esquinas en L, velo crema detrás, título condensado.

    Devuelve el diálogo sin abrir: quien la usa llama `page.open(dlg)` y `page.close(dlg)`.
    `acciones` son botones extra de la cabecera (el de cerrar ✕ se agrega solo);
    `on_cerrar` se llama después de cerrarla con ✕.

    Ojo: en Flet, al cerrar un diálogo abierto encima de otro, se cierran los dos.
    Para "volver" al diálogo anterior, ciérralo antes de abrir esta ventana y
    reábrelo en `on_cerrar` (ver Download FACS → Origen → Elegir…).
    """
    dlg: ft.AlertDialog | None = None
    if isinstance(subtitulo, str):
        subtitulo = etiqueta_fui(subtitulo)

    def cerrar_x(e):
        page.close(dlg)
        if on_cerrar:
            on_cerrar()

    cerrar = boton_icono("close", "Cerrar", cerrar_x)
    contenido = ft.Container(
        content=ft.Column(
            [
                ft.Row(
                    [ft.Column([titulo_fui(titulo), subtitulo], spacing=0, tight=True, expand=True),
                     *(acciones or []), cerrar],
                    vertical_alignment=ft.CrossAxisAlignment.START,
                ),
                ft.Divider(height=1, color=T.ON_SURFACE),
                ft.Container(content=cuerpo, expand=True),
                ft.Divider(height=1, color=T.OUTLINE),
                pie,
            ],
            spacing=T.ESPACIO_S,
            expand=True,
        ),
        padding=ft.padding.symmetric(horizontal=22, vertical=18),
        border=ft.border.all(1, T.OUTLINE_VARIANT),
        width=ancho,
        height=alto,
    )
    dlg = ft.AlertDialog(
        modal=True,
        content=ft.Stack([contenido, *_esquinas(T.ON_SURFACE)], width=ancho, height=alto),
        content_padding=0,
        title_padding=0,
        actions_padding=0,
        bgcolor=T.SURFACE,
        shape=ft.RoundedRectangleBorder(radius=0),
        barrier_color=T.VELO,
        elevation=0,
    )
    return dlg


def separador_grupo() -> ft.Divider:
    """Línea fina entre grupos de un panel."""
    return ft.Divider(height=1, thickness=1, color=T.OUTLINE_VARIANT)


class Registro:
    """Panel "Registro de actividad".

    `log()` muestra el mensaje con la hora y lo deja en logs/facret.log
    (ERROR si empieza con "Error"). `mostrar()` solo lo muestra en pantalla.
    """

    def __init__(self, logger: logging.Logger):
        self._logger = logger
        self._col = ft.Column(controls=[], scroll=ft.ScrollMode.AUTO, spacing=2, expand=True, auto_scroll=True)

    def build(self) -> ft.Container:
        limpiar = boton_icono("clear-all", "Limpiar registro", lambda e: self.limpiar())
        return ft.Container(
            content=ft.Column(
                [
                    titulo_panel("terminal", "Registro de actividad", limpiar),
                    ft.Container(content=self._col, padding=T.ESPACIO_S, expand=True),
                ],
                spacing=0,
                expand=True,
            ),
            **T.get_panel_style(),
            padding=ft.padding.symmetric(horizontal=T.ESPACIO_XS),
            expand=True,
        )

    def log(self, msg: str):
        (self._logger.error if msg.lstrip().startswith("Error") else self._logger.info)(msg)
        self.mostrar(msg)

    def mostrar(self, msg: str):
        color = T.ERROR if msg.lstrip().startswith("Error") else T.ON_SURFACE
        self._col.controls.append(
            ft.Row(
                [
                    ft.Text(datetime.now().strftime("%H:%M:%S"), size=12, color=T.ON_SURFACE_VARIANT,
                            font_family=T.FUENTE_NUMEROS),
                    ft.Text(msg, size=12, color=color, selectable=True, expand=True),
                ],
                spacing=T.ESPACIO_S,
                vertical_alignment=ft.CrossAxisAlignment.START,
            )
        )
        try:
            self._col.update()
        except Exception:
            pass   # el panel aún no está en pantalla

    def limpiar(self):
        self._col.controls.clear()
        try:
            self._col.update()
        except Exception:
            pass
