# =============================
# components/icon.py
# =============================
"""
Íconos de la app en un solo lugar.

Las páginas piden un ícono por nombre (`icon("trash")`) sin saber de qué
librería viene. Hoy se usa Codicons, la fuente de íconos de VS Code
(v0.0.45, © Microsoft, licencia CC BY 4.0, ver assets/fonts/CODICONS_LICENSE.txt).

Para agregar un ícono: busca su nombre y código en
https://microsoft.github.io/vscode-codicons/dist/codicon.html
(o en codicon.csv del paquete @vscode/codicons) y súmalo a CODICONS.

Para usar un SVG propio en el futuro, este es el único archivo que cambia.
"""
import flet as ft

FONT = "codicon"

# Fuente de íconos que gui.py registra en page.fonts (ruta relativa a src/assets/).
# Las fuentes de texto (Barlow) están en AppTheme.FUENTES.
FONTS = {FONT: "fonts/codicon.ttf"}

# nombre → código Unicode dentro de codicon.ttf
CODICONS = {
    "account":        0xEB99,
    "add":            0xEA60,
    "arrow-right":    0xEA9C,
    "bell":           0xEAA2,
    "calendar":       0xEAB0,
    "check":          0xEAB2,
    "chrome-close":    0xEAB8,   # botones de la ventana (barra de título propia)
    "chrome-maximize": 0xEAB9,
    "chrome-minimize": 0xEABA,
    "chrome-restore":  0xEABB,
    "chevron-down":   0xEAB4,
    "chevron-right":  0xEAB6,
    "clear-all":      0xEABF,
    "close":          0xEA76,
    "copy":           0xEBCC,
    "cloud-download": 0xEAC2,
    "code":           0xEAC4,
    "database":       0xEACE,
    "edit":           0xEA73,
    "ellipsis":       0xEA7C,
    "file":           0xEA7B,
    "file-code":      0xEAE9,
    "file-pdf":       0xEAEB,
    "file-text":      0xEC5E,
    "folder":         0xEA83,
    "folder-library": 0xEBDF,
    "folder-opened":  0xEAF7,
    "gear":           0xEAF8,
    "history":        0xEA82,
    "home":           0xEB06,
    "inbox":          0xEB09,
    "info":           0xEA74,
    "law":            0xEB12,
    "mail":           0xEB1C,
    "menu":           0xEB94,
    "person":         0xEA67,
    "play-circle":    0xEBA6,
    "question":       0xEB32,
    "refresh":        0xEB37,
    "remove":         0xEB3B,
    "rename":         0xEC61,
    "save":           0xEB4B,
    "search":         0xEA6D,
    "sign-out":       0xEA6E,
    "symbol-color":   0xEB5C,
    "symbol-numeric": 0xEA90,
    "terminal":       0xEA85,
    "trash":          0xEA81,
    "warning":        0xEA6C,
    "whole-word":     0xEB7E,
}


def icon(name: str, size: int = 16, color: str | None = None, tooltip: str | None = None) -> ft.Text:
    """Devuelve el ícono `nombre` como un control de Flet, con el tamaño y color pedidos."""
    code = CODICONS.get(name)
    if code is None:
        raise KeyError(f"Ícono desconocido: {name!r}. Agrégalo en components/icon.py")
    return ft.Text(
        chr(code),
        font_family=FONT,
        size=size,
        color=color,
        tooltip=tooltip,
    )
