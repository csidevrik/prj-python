"""Dónde guarda FACRET cada cosa (logic/app_paths.py). Todo en carpetas temporales."""
import logging
from pathlib import Path

from logic import app_paths
from logic import contracts_loader


def test_windows_folders_when_no_override(monkeypatch, tmp_path):
    for var in ("FACRET_CONFIG_DIR", "FACRET_DATA_DIR", "FACRET_LOG_FILE"):
        monkeypatch.delenv(var, raising=False)
    monkeypatch.setenv("APPDATA", str(tmp_path / "Roaming"))
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path / "Local"))
    assert app_paths.config_dir() == tmp_path / "Roaming" / "FACRET"
    assert app_paths.data_dir() == tmp_path / "Roaming" / "FACRET" / "data"
    assert app_paths.log_file() == tmp_path / "Local" / "FACRET" / "logs" / "facret.log"   # aparte
    assert app_paths.etapa_state_file() == tmp_path / "Local" / "FACRET" / "etapa_estado.json"


def test_tests_never_use_the_real_folders():
    for path in (app_paths.config_dir(), app_paths.data_dir(), app_paths.log_file()):
        assert "facret_pruebas" in str(path)


def _project_with(tmp_path, monkeypatch, files: dict[str, str]):
    project = tmp_path / "proyecto"
    for rel, text in files.items():
        (project / "data" / rel).parent.mkdir(parents=True, exist_ok=True)
        (project / "data" / rel).write_text(text, encoding="utf-8")
    monkeypatch.setattr(app_paths, "PROJECT_ROOT", project)
    monkeypatch.setenv("FACRET_DATA_DIR", str(tmp_path / "appdata_data"))
    return project


def test_first_use_copies_old_data_and_keeps_the_original(tmp_path, monkeypatch):
    project = _project_with(tmp_path, monkeypatch, {"contracts/A.json": "{}", "informes/cargas/x.csv": "1"})
    contracts = app_paths.seed_from_project("contracts")
    assert (contracts / "A.json").exists()
    assert (project / "data" / "contracts" / "A.json").exists()             # el original sigue ahí
    assert (app_paths.etapa_loads_dir() / "x.csv").read_text() == "1"


def test_existing_data_is_never_overwritten(tmp_path, monkeypatch):
    _project_with(tmp_path, monkeypatch, {"agencias.json": "viejo"})
    target = app_paths.data_dir() / "agencias.json"
    target.parent.mkdir(parents=True)
    target.write_text("editado", encoding="utf-8")
    app_paths.seed_from_project("agencias.json")
    assert target.read_text(encoding="utf-8") == "editado"


def test_contracts_page_has_no_data_instead_of_crashing(tmp_path, monkeypatch):
    _project_with(tmp_path, monkeypatch, {})                                 # ni datos nuevos ni viejos
    assert contracts_loader.load_agencias() == {}
    assert contracts_loader.load_servicios_flat() == []


def test_log_that_cannot_be_written_does_not_stop_the_app(tmp_path, monkeypatch):
    from logic import logger as facret_logger
    root = logging.getLogger(facret_logger.RAIZ)
    saved = root.handlers[:]
    blocker = tmp_path / "soy_un_archivo"
    blocker.write_text("x")
    try:
        root.handlers.clear()
        # la "carpeta" del log es un archivo: no se puede crear → OSError, que NO debe escaparse
        logger = facret_logger.setup_logging(log_file=blocker / "logs" / "facret.log")
        logger.info("la app sigue")
        assert not any(isinstance(h, logging.FileHandler) for h in logger.handlers)
        assert logger.handlers                                               # consola o nulo
    finally:
        root.handlers[:] = saved
