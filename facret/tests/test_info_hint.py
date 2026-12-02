"""Ficha de información al costado de una fila (components/info_hint.py)."""
import flet as ft

from components.info_hint import _GAP, _WIDTH, InfoHint
from config.theme import AppTheme


class FakePage:
    def __init__(self, width=1200):
        self.data = {}
        self.overlay = []
        self.width = width
        self.updates = 0

    def update(self):
        self.updates += 1


def test_one_hint_per_page_and_attach_wraps_the_row():
    page = FakePage()
    hint = InfoHint.for_page(page)
    assert InfoHint.for_page(page) is hint
    wrapped = hint.attach(ft.Container(), "texto", anchor_width=300)
    assert isinstance(wrapped, ft.GestureDetector)


def test_shows_to_the_right_of_the_row_at_its_height():
    page = FakePage()
    hint = InfoHint.for_page(page)
    hint._token = 7
    hint._show(7, "Descripción", row_left=250, row_top=330, anchor_width=300)
    box = hint._box
    assert box.visible and box in page.overlay
    assert (box.left, box.top) == (250 + 300 + _GAP, 330)
    assert hint._text.value == "Descripción"
    assert box.border.left.color == AppTheme.OUTLINE   # colores de la paleta activa


def test_goes_to_the_left_when_it_does_not_fit():
    page = FakePage(width=700)
    hint = InfoHint.for_page(page)
    hint._token = 1
    hint._show(1, "x", row_left=400, row_top=10, anchor_width=200)
    assert hint._box.left == 400 - _WIDTH - _GAP


def test_does_not_show_if_the_mouse_already_left():
    page = FakePage()
    hint = InfoHint.for_page(page)
    hint._token = 3
    hint.hide()                      # salir de la fila invalida lo pendiente
    hint._show(3, "x", row_left=0, row_top=0, anchor_width=100)
    assert not hint._box.visible
