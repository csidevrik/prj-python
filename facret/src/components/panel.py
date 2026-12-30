# =============================
# components/panel.py
# =============================
"""
Piezas del estilo compacto que comparten todas las páginas:

- page_header(), two_column_page(), single_column_page(): encabezado y estructura de una página.
- panel_title(): encabezado de un panel (ícono + título + botón opcional) y una línea.
- group_title(), group_separator(): franja de un paso (número en círculo + nombre) y línea entre pasos.
- action_row(): fila de una lista de acciones (ícono + texto, fondo suave al pasar el ratón).
- key_value_row(), stat_tile(): fila "etiqueta  valor" y tarjeta con una cifra destacada.
- icon_button(), text_button(): botón de solo ícono, y botón chico con ícono + palabra.
- fui_title(), fui_label(), floating_window(): rasgos FUI (títulos condensados, ventana con esquinas en L).
- ActivityLog: panel "Registro de actividad" con hora en cada línea; escribe también en logs/facret.log.
"""
import logging
from datetime import datetime

import flet as ft

from components.icon import icon
from config.theme import AppTheme as T


def page_header(icon_name: str, title: str, subtitle: str, extra: ft.Control | None = None) -> ft.Container:
    """Barra de título de una página: ícono + título + subtítulo en una sola línea
    (+ un botón opcional a la derecha)."""
    row = [
        icon(icon_name, size=18, color=T.PRIMARY),
        ft.Text(title, size=T.TEXT_TITLE, weight=ft.FontWeight.W_600, color=T.ON_SURFACE),
        ft.Text(subtitle, size=T.TEXT_SMALL, color=T.ON_SURFACE_VARIANT),
    ]
    if extra:
        row += [ft.Container(expand=True), extra]
    return ft.Container(
        content=ft.Row(
            row,
            spacing=T.SPACE_S,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        padding=ft.padding.symmetric(horizontal=T.SPACE_L, vertical=T.SPACE_M),
        bgcolor=T.SURFACE,
    )


def two_column_page(header: ft.Control, left_panel: ft.Control, right_panel: ft.Control,
                        left_width: int = 300) -> ft.Container:
    """Estructura común: encabezado arriba; panel de trabajo a la izquierda con su alto
    natural y el panel derecho (registro) con todo el alto disponible."""
    return ft.Container(
        content=ft.Column(
            [
                header,
                ft.Divider(height=1, color=T.OUTLINE),
                ft.Container(
                    content=ft.Row(
                        [
                            ft.Column([left_panel], width=left_width, scroll=ft.ScrollMode.AUTO),
                            right_panel,
                        ],
                        spacing=T.SPACE_M,
                        vertical_alignment=ft.CrossAxisAlignment.STRETCH,
                        expand=True,
                    ),
                    expand=True,
                    padding=T.SPACE_M,
                ),
            ],
            spacing=0,
            expand=True,
        ),
        expand=True,
        bgcolor=T.SURFACE_VARIANT,
    )


def single_column_page(header: ft.Control, body: ft.Control) -> ft.Container:
    """Estructura común de una página de una columna: encabezado arriba y el
    contenido debajo, con desplazamiento si no cabe."""
    return ft.Container(
        content=ft.Column(
            [
                header,
                ft.Divider(height=1, color=T.OUTLINE),
                ft.Container(
                    content=ft.Column([body], scroll=ft.ScrollMode.AUTO, expand=True),
                    expand=True,
                    padding=T.SPACE_M,
                ),
            ],
            spacing=0,
            expand=True,
        ),
        expand=True,
        bgcolor=T.SURFACE_VARIANT,
    )


def action_row(icon_name: str, label: str, on_click, detail: str | None = None,
               trailing: str | None = None) -> ft.Container:
    """Fila de una lista de acciones: ícono + texto (+ detalle en gris y un ícono al final).
    Fondo suave al pasar el ratón."""
    def on_hover(e):
        e.control.bgcolor = T.SECONDARY_CONTAINER if e.data == "true" else None
        e.control.update()

    row = [
        icon(icon_name, size=16, color=T.PRIMARY),
        ft.Text(label, size=T.TEXT, color=T.ON_SURFACE, expand=detail is None),
    ]
    if detail:
        row.append(ft.Text(detail, size=T.TEXT_SMALL, color=T.ON_SURFACE_VARIANT, expand=True,
                           no_wrap=True, overflow=ft.TextOverflow.ELLIPSIS))
    if trailing:
        row.append(icon(trailing, size=14, color=T.ON_SURFACE_VARIANT))
    return ft.Container(
        content=ft.Row(row, spacing=T.SPACE_S, vertical_alignment=ft.CrossAxisAlignment.CENTER),
        height=T.ROW_HEIGHT,
        margin=ft.margin.symmetric(horizontal=T.SPACE_XS),
        padding=ft.padding.only(left=T.SPACE_L, right=T.SPACE_S),
        border_radius=T.RADIUS,
        on_hover=on_hover,
        on_click=on_click,
        ink=True,
    )


def key_value_row(label: str, value: str, numeric: bool = False, label_width: int = 96) -> ft.Row:
    """Fila "etiqueta  valor" de una ficha de datos. `numeric=True` muestra el valor
    en letra de ancho fijo (códigos, montos, fechas)."""
    return ft.Row(
        [
            ft.Text(label, size=T.TEXT_SMALL, color=T.ON_SURFACE_VARIANT, width=label_width),
            ft.Text(value, size=T.TEXT_SMALL if numeric else T.TEXT, color=T.ON_SURFACE,
                    font_family=T.FONT_NUMBERS if numeric else None, selectable=True, expand=True),
        ],
        spacing=T.SPACE_S,
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
    )


def stat_tile(label: str, value: str, numeric: bool = True) -> ft.Container:
    """Tarjeta con una cifra destacada y su etiqueta condensada arriba."""
    return ft.Container(
        content=ft.Column(
            [
                fui_label(label),
                ft.Text(value, size=T.TEXT_FIGURE, weight=ft.FontWeight.W_600, color=T.ON_SURFACE,
                        font_family=T.FONT_NUMBERS if numeric else None),
            ],
            spacing=T.SPACE_XS,
            tight=True,
        ),
        **T.get_panel_style(),
        padding=ft.padding.symmetric(horizontal=T.SPACE_M, vertical=T.SPACE_S),
        expand=True,
    )


def panel_title(icon_name: str, text: str, extra: ft.Control | None = None) -> ft.Control:
    """Encabezado común de los paneles: ícono + título (+ botón) y una línea."""
    row = [
        icon(icon_name, size=16, color=T.ON_SURFACE_VARIANT),
        ft.Text(text, size=T.TEXT, weight=ft.FontWeight.W_600, color=T.ON_SURFACE),
        ft.Container(expand=True),
    ]
    if extra:
        row.append(extra)
    return ft.Column(
        [
            ft.Container(
                content=ft.Row(row, spacing=T.SPACE_S, vertical_alignment=ft.CrossAxisAlignment.CENTER),
                height=36,
                padding=ft.padding.symmetric(horizontal=T.SPACE_S),
            ),
            ft.Divider(height=1, color=T.OUTLINE),
        ],
        spacing=0,
    )


def group_title(number: int, name: str, extra: ft.Control | None = None) -> ft.Container:
    """Franja de un paso: número en círculo + nombre en mayúsculas, sobre fondo suave."""
    circle = ft.Container(
        content=ft.Text(str(number), size=10, weight=ft.FontWeight.W_700, color=T.ON_PRIMARY),
        width=16,
        height=16,
        border_radius=8,
        bgcolor=T.PRIMARY,
        alignment=ft.alignment.center,
    )
    row = [
        circle,
        ft.Text(name.upper(), size=T.TEXT_SMALL, weight=ft.FontWeight.W_700, color=T.PRIMARY),
    ]
    if extra:
        row += [ft.Container(expand=True), extra]
    return ft.Container(
        content=ft.Row(row, spacing=T.SPACE_S, vertical_alignment=ft.CrossAxisAlignment.CENTER),
        height=26,
        bgcolor=T.SURFACE_VARIANT,
        padding=ft.padding.only(left=T.SPACE_M, right=T.SPACE_XS),
    )


def icon_button(icon_name: str, tooltip: str, on_click) -> ft.IconButton:
    """Botón de solo ícono: 16 px en color de texto, fondo suave al pasar el ratón y tooltip."""
    return ft.IconButton(
        content=icon(icon_name, size=16, color=T.ON_SURFACE),
        tooltip=tooltip,
        on_click=on_click,
        hover_color=T.SECONDARY_CONTAINER,
        style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=T.RADIUS), padding=6),
    )


def text_button(icon_name: str, text: str, on_click, tooltip: str | None = None) -> ft.OutlinedButton:
    """Botón chico con ícono + palabra y borde fino: para la acción principal de una sección."""
    return ft.OutlinedButton(
        content=ft.Row(
            [icon(icon_name, size=14, color=T.PRIMARY),
             ft.Text(text, size=T.TEXT_SMALL, weight=ft.FontWeight.W_600, color=T.PRIMARY)],
            spacing=T.SPACE_XS,
            tight=True,
        ),
        tooltip=tooltip,
        on_click=on_click,
        height=22,
        style=ft.ButtonStyle(
            shape=ft.RoundedRectangleBorder(radius=T.RADIUS),
            padding=ft.padding.symmetric(horizontal=T.SPACE_S),
            side=ft.BorderSide(1, T.PRIMARY),
            bgcolor=T.SURFACE,
            overlay_color=T.SECONDARY_CONTAINER,
        ),
    )


def fui_title(text: str, size: int = 17, color: str | None = None) -> ft.Text:
    """Título condensado en mayúsculas con letras separadas (rasgo FUI)."""
    return ft.Text(text.upper(), font_family=T.FONT_TITLES, size=size, color=color or T.ON_SURFACE,
                   style=ft.TextStyle(letter_spacing=1.6))


def fui_label(text: str, color: str | None = None) -> ft.Text:
    """Etiqueta chica condensada en mayúsculas (RUTA, CANCELAR, subtítulos)."""
    return ft.Text(text.upper(), font_family=T.FONT_TITLES, size=12,
                   color=color or T.ON_SURFACE_VARIANT, style=ft.TextStyle(letter_spacing=1.2))


def _corner_brackets(color: str, length: int = 14, thickness: float = 1.5) -> list[ft.Control]:
    """Cuatro esquinas en L para enmarcar una ventana flotante."""
    side = ft.BorderSide(thickness, color)

    def corner(borders, **pos):
        return ft.Container(width=length, height=length, border=ft.Border(**{b: side for b in borders}), **pos)

    return [corner(("left", "top"), left=0, top=0), corner(("right", "top"), right=0, top=0),
            corner(("left", "bottom"), left=0, bottom=0), corner(("right", "bottom"), right=0, bottom=0)]


def floating_window(page: ft.Page, title: str, subtitle: ft.Control | str, body: ft.Control,
                     footer: ft.Control, actions: list[ft.Control] | None = None,
                     width: int = 470, height: int = 540, on_close=None) -> ft.AlertDialog:
    """Ventana flotante con rasgos FUI: esquinas en L, velo crema detrás, título condensado.

    Devuelve el diálogo sin abrir: quien la usa llama `page.open(dlg)` y `page.close(dlg)`.
    `acciones` son botones extra de la cabecera (el de cerrar ✕ se agrega solo);
    `on_close` se llama después de cerrarla con ✕.

    Ojo: en Flet, al cerrar un diálogo abierto encima de otro, se cierran los dos.
    Para "volver" al diálogo anterior, ciérralo antes de abrir esta ventana y
    reábrelo en `on_close` (ver Download FACS → Origen → Elegir…).
    """
    dlg: ft.AlertDialog | None = None
    if isinstance(subtitle, str):
        subtitle = fui_label(subtitle)

    def close_x(e):
        page.close(dlg)
        if on_close:
            on_close()

    close = icon_button("close", "Cerrar", close_x)
    frame = ft.Container(
        content=ft.Column(
            [
                ft.Row(
                    [ft.Column([fui_title(title), subtitle], spacing=0, tight=True, expand=True),
                     *(actions or []), close],
                    vertical_alignment=ft.CrossAxisAlignment.START,
                ),
                ft.Divider(height=1, color=T.ON_SURFACE),
                ft.Container(content=body, expand=True),
                ft.Divider(height=1, color=T.OUTLINE),
                footer,
            ],
            spacing=T.SPACE_S,
            expand=True,
        ),
        padding=ft.padding.symmetric(horizontal=22, vertical=18),
        border=ft.border.all(1, T.OUTLINE_VARIANT),
        width=width,
        height=height,
    )
    dlg = ft.AlertDialog(
        modal=True,
        content=ft.Stack([frame, *_corner_brackets(T.ON_SURFACE)], width=width, height=height),
        content_padding=0,
        title_padding=0,
        actions_padding=0,
        bgcolor=T.SURFACE,
        shape=ft.RoundedRectangleBorder(radius=0),
        barrier_color=T.BACKDROP,
        elevation=0,
    )
    return dlg


def _field_style() -> dict:
    """Estilo común de los campos de formulario: borde fino como el buscador, etiqueta flotante."""
    return dict(
        border=ft.InputBorder.OUTLINE,
        border_color=T.OUTLINE,
        focused_border_color=T.PRIMARY,
        border_radius=T.RADIUS,
        text_size=T.TEXT,
        label_style=ft.TextStyle(size=T.TEXT, color=T.ON_SURFACE_VARIANT),
        hint_style=ft.TextStyle(size=T.TEXT_SMALL, color=T.ON_SURFACE_VARIANT),
        content_padding=ft.padding.symmetric(horizontal=T.SPACE_M, vertical=T.SPACE_S),
        dense=True,
    )


def form_field(label: str, hint: str = "", multiline: bool = False, formatter=None, validator=None,
               required: bool = False, **kwargs) -> ft.TextField:
    """Campo de texto de formulario con el estilo del buscador (borde fino, etiqueta flotante).

    - `formatter(texto) -> texto`: limpia lo escrito mientras se escribe: quita lo no permitido y pone los
      guiones de la fecha. Se hace en Python y no con `ft.InputFilter`, porque ese filtro del cliente
      impedía borrar el último carácter del campo.
    - `validator(texto) -> mensaje | None`: se revisa al salir del campo y al guardar; el mensaje sale debajo.
    - `required`: vacío cuenta como error ("Obligatorio") al guardar.
    Para revisar varios campos a la vez, ver `check_field`.
    """
    field = ft.TextField(
        label=label, hint_text=hint,
        multiline=multiline, min_lines=3 if multiline else 1, max_lines=5 if multiline else 1,
        **_field_style(), **kwargs,
    )
    field.data = {"validator": validator, "required": required}

    def on_change(e):
        if formatter:
            field.value = formatter(field.value or "")
        field.error_text = None   # el error se vuelve a calcular al salir del campo
        field.update()

    field.on_change = on_change
    field.on_blur = lambda e: check_field(field)
    return field


def check_field(field: ft.TextField) -> bool:
    """Revisa un campo creado con `form_field`: pone o quita el mensaje de error y dice si está bien."""
    cfg = field.data if isinstance(field.data, dict) else {}
    value = (field.value or "").strip()
    error = None
    if not value:
        if cfg.get("required"):
            error = "Obligatorio"
    elif cfg.get("validator"):
        error = cfg["validator"](value)
    field.error_text = error
    if field.page:
        field.update()
    return error is None


def form_dropdown(label: str, options: list[str], **kwargs) -> ft.Dropdown:
    """Lista desplegable de formulario con el mismo estilo que `form_field`."""
    return ft.Dropdown(
        label=label,
        options=[ft.dropdown.Option(opt) for opt in options],
        **_field_style(), **kwargs,
    )


def search_box(hint: str, on_change, filled: bool = False, height: int = 32) -> tuple[ft.Container, ft.TextField]:
    """Buscador con la lupa siempre visible (el `prefix` de Flet solo se ve con foco).

    Devuelve (caja, campo): la caja va en la interfaz; el campo sirve para leer o
    limpiar el texto. `filled=True` usa fondo suave sin borde (header); si no, borde fino.
    """
    field = ft.TextField(
        hint_text=hint,
        text_size=T.TEXT,
        border=ft.InputBorder.NONE,
        content_padding=ft.padding.symmetric(horizontal=0, vertical=0),
        dense=True,
        expand=True,
        on_change=on_change,
    )
    box = ft.Container(
        content=ft.Row([icon("search", size=14, color=T.ON_SURFACE_VARIANT), field],
                       spacing=T.SPACE_S, vertical_alignment=ft.CrossAxisAlignment.CENTER),
        height=height,
        padding=ft.padding.symmetric(horizontal=T.SPACE_S),
        bgcolor=T.SOFT_BACKGROUND if filled else T.SURFACE,
        border=None if filled else ft.border.all(1, T.OUTLINE),
        border_radius=T.RADIUS,
        expand=True,
    )
    return box, field


def group_separator() -> ft.Divider:
    """Línea fina entre grupos de un panel."""
    return ft.Divider(height=1, thickness=1, color=T.OUTLINE_VARIANT)


class ActivityLog:
    """Panel "Registro de actividad".

    `log()` muestra el mensaje con la hora y lo deja en logs/facret.log
    (ERROR si empieza con "Error"). `mostrar()` solo lo muestra en pantalla.
    """

    def __init__(self, logger: logging.Logger):
        self._logger = logger
        self._col = ft.Column(controls=[], scroll=ft.ScrollMode.AUTO, spacing=2, expand=True, auto_scroll=True)

    def build(self) -> ft.Container:
        clear = icon_button("clear-all", "Limpiar registro", lambda e: self.clear())
        return ft.Container(
            content=ft.Column(
                [
                    panel_title("terminal", "Registro de actividad", clear),
                    ft.Container(content=self._col, padding=T.SPACE_S, expand=True),
                ],
                spacing=0,
                expand=True,
            ),
            **T.get_panel_style(),
            padding=ft.padding.symmetric(horizontal=T.SPACE_XS),
            expand=True,
        )

    def log(self, msg: str):
        (self._logger.error if msg.lstrip().startswith("Error") else self._logger.info)(msg)
        self.show(msg)

    def show(self, msg: str):
        color = T.ERROR if msg.lstrip().startswith("Error") else T.ON_SURFACE
        self._col.controls.append(
            ft.Row(
                [
                    ft.Text(datetime.now().strftime("%H:%M:%S"), size=12, color=T.ON_SURFACE_VARIANT,
                            font_family=T.FONT_NUMBERS),
                    ft.Text(msg, size=12, color=color, selectable=True, expand=True),
                ],
                spacing=T.SPACE_S,
                vertical_alignment=ft.CrossAxisAlignment.START,
            )
        )
        try:
            self._col.update()
        except Exception:
            pass   # el panel aún no está en pantalla

    def clear(self):
        self._col.controls.clear()
        try:
            self._col.update()
        except Exception:
            pass
