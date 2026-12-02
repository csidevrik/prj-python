"""Configuración fuera del programa y a prueba de daños (logic/config_manager.py).

Cada prueba usa su propia carpeta temporal: nunca se toca %APPDATA%\\FACRET."""
import json

import pytest

from logic import config_manager as cm


@pytest.fixture
def cfg(tmp_path, monkeypatch):
    """Configuración en una carpeta temporal y sin configuración vieja que migrar."""
    monkeypatch.setattr(cm, "CONFIG_PATH", tmp_path / "FACRET" / cm.FILE_NAME)
    monkeypatch.setattr(cm, "LEGACY_PATH", tmp_path / "proyecto" / cm.FILE_NAME)
    monkeypatch.setattr(cm, "_problem", None)
    monkeypatch.setattr(cm, "_unreadable", False)
    return cm.CONFIG_PATH


def _write_raw(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def test_without_file_returns_defaults_without_personal_data(cfg):
    config = cm.load_config()
    assert config == cm.DEFAULT_CONFIG
    assert config["correo_destinatario"] == ""          # R9: sin correos personales en el código
    assert not cfg.exists()                              # leer no crea archivos


def test_save_and_load_keep_values_and_fill_missing_with_defaults(cfg):
    cm.save_config({"carpeta_trabajo": r"D:\trabajo", "paleta": "Emerald"})
    config = cm.load_config()
    assert config["carpeta_trabajo"] == r"D:\trabajo" and config["paleta"] == "Emerald"
    assert config["correo_remitente"] == cm.DEFAULT_CONFIG["correo_remitente"]


def test_each_save_keeps_a_backup_of_the_previous_version(cfg):
    cm.save_config({"paleta": "Rose"})
    cm.save_config({"paleta": "Emerald"})
    backup = json.loads(cfg.with_name(cm.FILE_NAME + ".bak").read_text(encoding="utf-8"))
    assert backup["paleta"] == "Rose"
    assert not list(cfg.parent.glob("*.tmp"))            # no quedan temporales


def test_damaged_file_is_set_aside_and_recovered_from_backup(cfg):
    cm.save_config({"paleta": "Rose"})
    cm.save_config({"paleta": "Emerald"})                # .bak = Rose, actual = Emerald
    _write_raw(cfg, '{"paleta": "Emerald",, }')          # una coma de más

    config = cm.load_config()                            # la app sigue funcionando
    assert config["paleta"] == "Rose"
    assert json.loads(cfg.read_text(encoding="utf-8"))["paleta"] == "Rose"   # el archivo quedó sano
    damaged = list(cfg.parent.glob("facs_config.dañado-*.json"))
    assert len(damaged) == 1 and ",," in damaged[0].read_text(encoding="utf-8")   # nada se pierde
    assert "copia de seguridad" in cm.config_problem()
    assert "línea 1, columna" in cm.config_problem()          # en español, con la ubicación del error


def test_damaged_file_without_backup_falls_back_to_defaults(cfg):
    _write_raw(cfg, "esto no es json")
    assert cm.load_config() == cm.DEFAULT_CONFIG
    assert "valores por defecto" in cm.config_problem()
    assert len(list(cfg.parent.glob("facs_config.dañado-*.json"))) == 1


def test_json_that_is_not_an_object_counts_as_damaged(cfg):
    _write_raw(cfg, "[1, 2, 3]")
    assert cm.load_config() == cm.DEFAULT_CONFIG
    assert cm.config_problem()


def test_a_value_that_cannot_be_saved_leaves_the_file_untouched(cfg):
    cm.save_config({"paleta": "Rose"})
    with pytest.raises(TypeError):
        cm.save_config({"paleta": object()})
    assert cm.load_config()["paleta"] == "Rose"


def test_first_run_copies_the_old_config_and_keeps_the_original(cfg):
    _write_raw(cm.LEGACY_PATH, json.dumps({"carpeta_trabajo": r"D:\viejo", "paleta": "Indigo"}))
    config = cm.load_config()
    assert config["carpeta_trabajo"] == r"D:\viejo"
    assert cfg.exists() and cm.LEGACY_PATH.exists()


def test_damaged_old_config_is_not_copied(cfg):
    _write_raw(cm.LEGACY_PATH, "{roto")
    assert cm.load_config() == cm.DEFAULT_CONFIG
    assert not cfg.exists()


def test_tests_never_point_at_the_real_appdata():
    assert "facret_pruebas" in str(cm._config_dir())
