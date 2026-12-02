"""Regla R14 (claudio.md): los colores solo se escriben en src/config/theme.py.

Si una página escribe un color a mano (`"#1a73e8"`, `ft.Colors.GREY_50`), ese
pedazo no cambia al elegir otra paleta. Esta prueba revisa todo src/ y falla
diciendo archivo y línea. Arreglo: usar el color por nombre desde AppTheme
(`T.PRIMARY`, `T.SURFACE_VARIANT`…) o, si no existe, agregarlo en theme.py.
"""
import re
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent / "src"
THEME = SRC / "config" / "theme.py"

# "#abc", "#aabbcc", "#aabbccdd" entre comillas, y constantes de color de Flet (ft.Colors.X / ft.colors.X)
HEX = re.compile(r"""["']#(?:[0-9A-Fa-f]{3}|[0-9A-Fa-f]{6}|[0-9A-Fa-f]{8})["']""")
FLET_COLOR = re.compile(r"\bft\.[Cc]olors\.([A-Z][A-Z0-9_]*)\b")
ALLOWED_FLET_COLORS = {"TRANSPARENT"}   # "sin color": no depende de la paleta


def find_hardcoded_colors(text: str) -> list[tuple[int, str]]:
    """[(número de línea, texto encontrado)] de los colores escritos a mano en `text`."""
    found = []
    for n, line in enumerate(text.splitlines(), start=1):
        code = line.split("#", 1)[0] if line.lstrip().startswith("#") else line   # comentarios de línea completa
        for m in HEX.finditer(code):
            found.append((n, m.group()))
        for m in FLET_COLOR.finditer(code):
            if m.group(1) not in ALLOWED_FLET_COLORS:
                found.append((n, m.group()))
    return found


def test_detector_finds_hex_and_flet_constants_but_allows_theme_names():
    sample = 'a = "#1a73e8"\nb = ft.Colors.GREY_50\nc = T.PRIMARY\nd = ft.Colors.TRANSPARENT\ne = ft.Colors.with_opacity(0.1, T.PRIMARY)\n'
    assert find_hardcoded_colors(sample) == [(1, '"#1a73e8"'), (2, "ft.Colors.GREY_50")]


def test_no_hardcoded_colors_outside_theme():
    problems = []
    for path in sorted(SRC.rglob("*.py")):
        if path == THEME:
            continue
        for line, match in find_hardcoded_colors(path.read_text(encoding="utf-8")):
            problems.append(f"{path.relative_to(SRC)}:{line}  {match}")
    assert not problems, (
        "Colores escritos a mano fuera de config/theme.py (regla R14). "
        "Usa el color por nombre desde AppTheme:\n  " + "\n  ".join(problems)
    )
