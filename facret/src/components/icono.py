# =============================
# components/icono.py
# =============================
"""
Íconos de la app en un solo lugar.

Las páginas piden un ícono por nombre (`icono("trash")`) sin saber de qué
librería viene. Hoy se usa Codicons, la fuente de íconos de VS Code
(v0.0.45, © Microsoft, licencia CC BY 4.0, ver assets/fonts/CODICONS_LICENSE.txt).

Para agregar un ícono: busca su nombre y código en
https://microsoft.github.io/vscode-codicons/dist/codicon.html
(o en codicon.csv del paquete @vscode/codicons) y súmalo a CODICONS.

Para usar un SVG propio en el futuro, este es el único archivo que cambia.
"""
import flet as ft

FUENTE = "codicon"

# Fuentes que gui.py registra en page.fonts (rutas relativas a src/assets/).
# "barlow" = Barlow Condensed SemiBold (licencia OFL, assets/fonts/BARLOW_LICENSE.txt),
# para los títulos de las ventanas flotantes (AppTheme.FUENTE_TITULOS).
FUENTES = {
    FUENTE: "fonts/codicon.ttf",
    "barlow": "fonts/BarlowCondensed-SemiBold.ttf",
}

# nombre → código Unicode dentro de codicon.ttf
CODICONS = {
    "account":        0xEB99,
    "calendar":       0xEAB0,
    "chevron-down":   0xEAB4,
    "chevron-right":  0xEAB6,
    "clear-all":      0xEABF,
    "close":          0xEA76,
    "cloud-download": 0xEAC2,
    "code":           0xEAC4,
    "edit":           0xEA73,
    "file-code":      0xEAE9,
    "file-pdf":       0xEAEB,
    "file-text":      0xEC5E,
    "folder":         0xEA83,
    "folder-library": 0xEBDF,
    "folder-opened":  0xEAF7,
    "history":        0xEA82,
    "inbox":          0xEB09,
    "mail":           0xEB1C,
    "play-circle":    0xEBA6,
    "refresh":        0xEB37,
    "remove":         0xEB3B,
    "rename":         0xEC61,
    "search":         0xEA6D,
    "symbol-numeric": 0xEA90,
    "terminal":       0xEA85,
    "trash":          0xEA81,
    "whole-word":     0xEB7E,
}


def icono(nombre: str, size: int = 16, color: str | None = None, tooltip: str | None = None) -> ft.Text:
    """Devuelve el ícono `nombre` como un control de Flet, con el tamaño y color pedidos."""
    codigo = CODICONS.get(nombre)
    if codigo is None:
        raise KeyError(f"Ícono desconocido: {nombre!r}. Agrégalo en components/icono.py")
    return ft.Text(
        chr(codigo),
        font_family=FUENTE,
        size=size,
        color=color,
        tooltip=tooltip,
    )
