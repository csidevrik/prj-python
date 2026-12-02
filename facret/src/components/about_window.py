# =============================
# components/about_window.py
# =============================
"""
Ventana flotante "Acerca de FACRET": versión, dónde están la configuración y el
registro, y créditos. Se abre desde el menú "…" del pie del menú lateral.

"Copiar datos" deja la versión y las rutas en el portapapeles, para pegarlas al
reportar un problema desde otra PC.
"""
import platform

import flet as ft
from flet.version import version as flet_version

from components.panel import floating_window, fui_label, key_value_row, text_button
from config.theme import AppTheme as T
from logic import config_manager
from logic.logger import LOG_FILE
from version import __version__

_LABEL_WIDTH = 110


def about_rows() -> list[tuple[str, list[tuple[str, str, bool]]]]:
    """Contenido de la ventana: [(grupo, [(etiqueta, valor, numérico)])]. Separado para probarlo."""
    return [
        ("Versión", [
            ("FACRET", __version__, True),
            ("Flet", flet_version, True),
            ("Python", platform.python_version(), True),
        ]),
        ("Archivos", [
            ("Configuración", str(config_manager.CONFIG_PATH), True),
            ("Registro", str(LOG_FILE), True),
        ]),
        ("Créditos", [
            ("Fuente de facturas", "Outlook local (COM)", False),
            ("Íconos", "Codicons © Microsoft, CC BY 4.0", False),
            ("Letra", "Barlow, SIL Open Font License", False),
        ]),
    ]


def about_text() -> str:
    """Los mismos datos en texto plano, para el portapapeles."""
    lines = []
    for group, rows in about_rows():
        if group == "Créditos":
            continue
        lines += [f"{label}: {value}" for label, value, _ in rows]
    return "\n".join(lines)


class AboutWindow:
    def __init__(self, page: ft.Page):
        self.page = page
        self._copied = fui_label("")

    def open(self):
        body = []
        for group, rows in about_rows():
            body.append(fui_label(group, color=T.PRIMARY))
            body += [key_value_row(label, value, numeric=numeric, label_width=_LABEL_WIDTH)
                     for label, value, numeric in rows]
            body.append(ft.Container(height=T.SPACE_S))
        footer = ft.Row(
            [self._copied, ft.Container(expand=True),
             text_button("copy", "Copiar datos", self._copy,
                         tooltip="Versión y rutas, para reportar un problema")],
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )
        self._dlg = floating_window(
            self.page, "Acerca de FACRET", "Facturas y retenciones de ETAPA · EMOV EP",
            ft.Column(body, spacing=T.SPACE_XS, scroll=ft.ScrollMode.AUTO),
            footer, width=520, height=440,
        )
        self.page.open(self._dlg)

    def _copy(self, e):
        self.page.set_clipboard(about_text())
        self._copied.value = "COPIADO"
        self._copied.update()
