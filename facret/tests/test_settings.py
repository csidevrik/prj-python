"""Opciones de Configuración: la lista (config/settings_schema.py) y la validación al
guardar (logic/settings.py). Configuración en una carpeta temporal, nunca %APPDATA%."""
import pytest

from components.icon import CODICONS
from config.settings_schema import GROUPS, SETTINGS, setting_by_key
from logic import config_manager as cm
from logic.settings import save_setting, validate


@pytest.fixture
def cfg(tmp_path, monkeypatch):
    monkeypatch.setattr(cm, "CONFIG_PATH", tmp_path / "FACRET" / cm.FILE_NAME)
    monkeypatch.setattr(cm, "LEGACY_PATH", tmp_path / "proyecto" / cm.FILE_NAME)
    monkeypatch.setattr(cm, "_problem", None)
    monkeypatch.setattr(cm, "_unreadable", False)
    return cm


# ── La lista de opciones ────────────────────────────────────────────────────

def test_schema_is_consistent():
    group_names = [name for name, _ in GROUPS]
    keys = [s.key for s in SETTINGS if s.key]
    assert len(keys) == len(set(keys)), "claves repetidas"
    for setting in SETTINGS:
        assert setting.group in group_names, f"{setting.label}: grupo desconocido"
        assert setting.description, f"{setting.label}: falta la descripción"
    for _, icon_name in GROUPS:
        assert icon_name in CODICONS


def test_settings_keep_the_keys_other_pages_read():
    for key in ("carpeta_trabajo", "carpeta_outlook", "correo_remitente", "paleta"):
        assert setting_by_key(key).key == key
    with pytest.raises(KeyError):
        setting_by_key("no_existe")


# ── Validación ──────────────────────────────────────────────────────────────

def test_folder_must_exist(tmp_path):
    folder = setting_by_key("carpeta_trabajo")
    assert validate(folder, str(tmp_path)) is None
    assert "no existe" in validate(folder, str(tmp_path / "no_existe"))
    assert "vacío" in validate(folder, "   ")


def test_email_must_look_like_an_email():
    sender = setting_by_key("correo_remitente")
    assert validate(sender, "info@comunicados-etapa.com") is None
    assert validate(sender, "info@comunicados-etapa") is not None
    assert validate(sender, "info comunicados") is not None


def test_outlook_folder_and_palette():
    assert validate(setting_by_key("carpeta_outlook"), r"Inbox\CONTRACT\ETAPA") is None
    assert validate(setting_by_key("carpeta_outlook"), r"\Inbox") is not None
    assert validate(setting_by_key("paleta"), "Emerald") is None
    assert validate(setting_by_key("paleta"), "Arcoíris") is not None


def test_read_only_option_cannot_be_saved():
    config_file = next(s for s in SETTINGS if not s.key)
    assert validate(config_file, "C:\\otro") is not None


# ── Guardar ─────────────────────────────────────────────────────────────────

def test_valid_value_is_saved_and_the_rest_is_kept(cfg, tmp_path):
    cfg.save_config({"paleta": "Rose", "ultima_descarga": {"correos": 3}})
    assert save_setting(setting_by_key("carpeta_trabajo"), f"  {tmp_path}  ") is None
    config = cfg.load_config()
    assert config["carpeta_trabajo"] == str(tmp_path)          # sin espacios sobrantes
    assert config["paleta"] == "Rose" and config["ultima_descarga"] == {"correos": 3}


def test_invalid_value_is_not_saved(cfg):
    cfg.save_config({"correo_remitente": "info@comunicados-etapa.com"})
    error = save_setting(setting_by_key("correo_remitente"), "esto no es un correo")
    assert error
    assert cfg.load_config()["correo_remitente"] == "info@comunicados-etapa.com"
