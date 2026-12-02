# =============================
# version.py
# =============================
"""
Versión de FACRET: el único lugar de donde la app la lee (Configuración → Acerca de
y, más adelante, el aviso de actualizaciones).

Formato MAYOR.MENOR.PARCHE (versionado semántico):
  - PARCHE (0.1.0 → 0.1.1): arreglos, sin cambios visibles de funciones.
  - MENOR  (0.1.1 → 0.2.0): funciones nuevas.
  - MAYOR  (0.9.0 → 1.0.0): cambios grandes o incompatibles (p. ej. otra forma de configuración).
Mientras sea 0.x, la app está en desarrollo; 1.0.0 es la primera versión "para usar en todas las PCs".

Al subir la versión, cambia también `version` en pyproject.toml:
la prueba tests/test_version.py falla si no coinciden.
"""

__version__ = "0.1.0"


def parse_version(text: str) -> tuple[int, ...]:
    """"0.11.0" → (0, 11, 0). Las versiones se comparan número por número:
    0.11.0 es mayor que 0.1.2 porque 11 > 1. Acepta una "v" al inicio ("v0.2.0")."""
    return tuple(int(part) for part in text.strip().lstrip("vV").split("."))
