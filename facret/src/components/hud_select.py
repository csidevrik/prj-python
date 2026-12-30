"""
Selector con tooltip estilo HUD: una lista angosta de ids (G1, G2…) y, al pasar el cursor por una
opción, una ficha semitransparente con su título, descripción y categoría, unida por una línea.

Se despliega en línea (empuja lo de abajo) en vez de flotar: así los clics y el hover siempre caen
dentro del control y funciona igual dentro de ventanas flotantes con scroll.

Uso:
    sel = HudSelect("Grupo", [HudOption("G1", "Agencias…", "Descripción", "ENLACES PRINCIPALES"), ...])
    sel.value          # "G1" o None
    sel.value = None   # limpia
"""

from dataclasses import dataclass
from typing import Callable, Optional

import flet as ft

from components.icon import icon
from config.theme import AppTheme as T

_ROW_H = 40      # alto de cada opción de la lista
_FIELD_H = 40    # alto del campo cerrado (el de un campo `dense` de formulario)
_FIELD_TEXT = T.TEXT
_HEAD_H = 28     # alto de la cabecera de la ficha
_TIP_W = 280     # ancho de la ficha
_TIP_H = 130     # alto estimado de la ficha (para no salirse por abajo de la lista)
_LINE_W = 28     # largo de la línea que une la opción con la ficha


@dataclass
class HudOption:
    """Una opción: `id` es lo que se guarda; el resto solo se muestra en la ficha."""
    id: str
    title: str
    description: str
    footer: str = ""


class HudSelect(ft.Column):
    """Campo + lista angosta + ficha HUD al pasar el cursor."""

    def __init__(self, label: str, options: list[HudOption], width: int = 140,
                 on_change: Optional[Callable[[Optional[str]], None]] = None):
        super().__init__(spacing=0, tight=True)
        self._label = label
        self._options = options
        self._field_width = width
        self._on_change = on_change
        self._value: Optional[str] = None
        self._open = False
        self._error = False

        self._field = ft.Container(
            height=_FIELD_H, width=width, padding=ft.padding.symmetric(horizontal=T.SPACE_M),
            border_radius=T.RADIUS, on_click=self._toggle,
        )
        self._row_texts = [ft.Text(opt.id, size=T.TEXT, color=T.ON_SURFACE) for opt in options]
        self._rows = [self._build_row(i) for i in range(len(options))]
        self._list = ft.Container(
            ft.Column(self._rows, spacing=0, tight=True),
            width=width, bgcolor=T.SURFACE, border=ft.border.all(1, T.OUTLINE),
            border_radius=T.RADIUS, on_hover=self._on_list_hover,
        )
        self._line = ft.Container(width=_LINE_W, height=1, bgcolor=T.PRIMARY)
        self._tip_body = ft.Container()
        self._tip = ft.Container(width=_TIP_W, content=self._tip_body)
        self._side = ft.Row(
            [self._line, self._tip], spacing=0, vertical_alignment=ft.CrossAxisAlignment.START,
            visible=False,
        )
        self._panel = ft.Row(
            [self._list, self._side], spacing=0, vertical_alignment=ft.CrossAxisAlignment.START,
            visible=False,
        )
        self.controls = [self._field, self._panel]
        self._render_field()

    # ── valor ──────────────────────────────────────────────────────────────
    @property
    def value(self) -> Optional[str]:
        return self._value

    @value.setter
    def value(self, new_value: Optional[str]):
        self._value = new_value
        self._render_field()
        if self.page:
            self.update()

    # ── construcción ───────────────────────────────────────────────────────
    def _build_row(self, idx: int) -> ft.Container:
        return ft.Container(
            self._row_texts[idx],
            height=_ROW_H, padding=ft.padding.only(left=T.SPACE_M, right=T.SPACE_M),
            alignment=ft.alignment.center_left,
            border=ft.border.only(left=ft.BorderSide(3, ft.Colors.TRANSPARENT)),
            on_click=lambda _, i=idx: self._select(i),
            on_hover=lambda e, i=idx: self._on_row_hover(i, e.data == "true"),
        )

    def _style_rows(self, hover_idx: Optional[int]):
        """Marca la opción activa como en el resto de la app: barra y texto tomate (T.ACCENT) y velo suave.
        Activa = la que tiene el cursor; sin cursor, la que está elegida."""
        for i, (row, text) in enumerate(zip(self._rows, self._row_texts)):
            active = i == hover_idx if hover_idx is not None else self._options[i].id == self._value
            row.bgcolor = ft.Colors.with_opacity(0.08, T.ACCENT) if active else None
            row.border = ft.border.only(left=ft.BorderSide(3, T.ACCENT if active else ft.Colors.TRANSPARENT))
            text.color = T.ACCENT if active else T.ON_SURFACE
            text.weight = ft.FontWeight.W_600 if active else None

    def _render_field(self):
        arrow = icon("chevron-down", size=16, color=T.ON_SURFACE_VARIANT)
        if self._value:
            text = ft.Column(
                [ft.Text(self._label, size=T.TEXT_SMALL, color=T.ON_SURFACE_VARIANT),
                 ft.Text(self._value, size=_FIELD_TEXT, color=T.ON_SURFACE)],
                spacing=0, alignment=ft.MainAxisAlignment.CENTER,
            )
        else:
            text = ft.Text(self._label, size=_FIELD_TEXT, color=T.ON_SURFACE_VARIANT)
        self._field.content = ft.Row(
            [text, arrow], alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )
        # Mismo borde que los campos de formulario (panel.form_field): fino, primario con foco, rojo con error
        if self._error and not self._open:
            self._field.border = ft.border.all(1, T.ERROR)
        else:
            self._field.border = ft.border.all(2 if self._open else 1, T.PRIMARY if self._open else T.OUTLINE)

    def _render_tip(self, idx: int):
        opt = self._options[idx]
        center = idx * _ROW_H + _ROW_H // 2
        list_h = len(self._options) * _ROW_H
        tip_top = max(0, min(center - _HEAD_H // 2, list_h - _TIP_H))
        self._line.margin = ft.margin.only(top=center)
        self._tip.margin = ft.margin.only(top=tip_top)

        chip = ft.Container(
            ft.Text(opt.id, size=T.TEXT_SMALL, color=T.ON_PRIMARY, font_family=T.FONT_NUMBERS),
            border=ft.border.all(1, T.PRIMARY_CONTAINER), padding=ft.padding.symmetric(horizontal=T.SPACE_S),
        )
        header = ft.Container(
            ft.Row([chip, ft.Text(opt.title.upper(), size=T.TEXT, color=T.ON_PRIMARY,
                                  font_family=T.FONT_TITLES, weight=ft.FontWeight.W_600)],
                   spacing=T.SPACE_S, vertical_alignment=ft.CrossAxisAlignment.CENTER),
            height=_HEAD_H, bgcolor=T.PRIMARY, padding=ft.padding.symmetric(horizontal=T.SPACE_M),
        )
        body = ft.Container(
            ft.Text(opt.description, size=T.TEXT_SMALL, color=T.ON_PRIMARY),
            padding=T.SPACE_M,
        )
        parts = [header, body]
        if opt.footer:
            parts.append(ft.Container(
                ft.Text(f"CATEGORÍA · {opt.footer.upper()}", size=T.TEXT_SMALL,
                        color=T.PRIMARY_CONTAINER, font_family=T.FONT_NUMBERS),
                padding=ft.padding.symmetric(horizontal=T.SPACE_M, vertical=T.SPACE_S),
                border=ft.border.only(top=ft.BorderSide(1, ft.Colors.with_opacity(0.45, T.PRIMARY_CONTAINER))),
            ))
        self._tip.content = ft.Column(parts, spacing=0, tight=True)
        self._tip.bgcolor = ft.Colors.with_opacity(0.9, T.ON_SURFACE)
        self._tip.border = ft.border.all(1, ft.Colors.with_opacity(0.8, T.PRIMARY_CONTAINER))
        self._tip.border_radius = 2

    # ── eventos ────────────────────────────────────────────────────────────
    def _toggle(self, _=None):
        self._open = not self._open
        self._panel.visible = self._open
        self._side.visible = False
        self._style_rows(None)
        self._render_field()
        self.update()

    def _on_row_hover(self, idx: int, entering: bool):
        if not entering:
            return
        self._style_rows(idx)
        self._render_tip(idx)
        self._side.visible = True
        self.update()

    def _on_list_hover(self, e):
        if e.data != "true":
            self._side.visible = False
            self._style_rows(None)
            self.update()

    def set_error(self, error: bool):
        """Marca el campo con borde rojo (por ejemplo, un obligatorio sin elegir)."""
        self._error = error
        self._render_field()
        if self.page:
            self.update()

    def _select(self, idx: int):
        self._value = self._options[idx].id
        self._error = False
        self._open = False
        self._panel.visible = False
        self._side.visible = False
        self._render_field()
        self.update()
        if self._on_change:
            self._on_change(self._value)
