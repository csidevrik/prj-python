"""La versión vive en src/version.py y pyproject.toml debe decir lo mismo."""
import tomllib
from pathlib import Path

from version import __version__, parse_version

PYPROJECT = Path(__file__).resolve().parent.parent / "pyproject.toml"


def test_pyproject_matches_app_version():
    data = tomllib.loads(PYPROJECT.read_text(encoding="utf-8"))
    assert data["tool"]["poetry"]["version"] == __version__, (
        "La versión de pyproject.toml y la de src/version.py no coinciden: cambia las dos")


def test_versions_compare_number_by_number():
    assert parse_version("0.11.0") > parse_version("0.1.2")
    assert parse_version("v1.0.0") > parse_version("0.99.9")
    assert parse_version("0.2.0") == (0, 2, 0)
