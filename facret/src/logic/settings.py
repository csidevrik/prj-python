# =============================
# logic/settings.py
# =============================
"""
Validar y guardar las opciones de Configuración (config/settings_schema.py).

Todo cambio pasa por save_setting(): si el valor no es válido, NO se guarda nada
y se devuelve el motivo para mostrarlo en pantalla. Así la configuración solo
recibe valores que la app puede usar.
"""
import os
import re
from typing import Any

from config.settings_schema import EMAIL, FOLDER, OUTLOOK_FOLDER, PALETTE, Setting
from config.theme import PALETTES
from logic.config_manager import load_config, save_config
from logic.logger import get_logger

logger = get_logger(__name__)

_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def validate(setting: Setting, value: Any) -> str | None:
    """El motivo por el que `value` no sirve para `setting`, o None si es válido."""
    if not setting.key:
        return f"«{setting.label}» no se puede cambiar"
    if not isinstance(value, str) or not value.strip():
        return f"«{setting.label}» no puede quedar vacío"
    value = value.strip()
    if setting.kind == FOLDER and not os.path.isdir(value):
        return f"La carpeta no existe: {value}"
    if setting.kind == OUTLOOK_FOLDER and value.startswith(("/", "\\")) and not value.startswith("\\\\"):
        return "La carpeta de Outlook empieza con el nombre de la bandeja, por ejemplo: Inbox\\ETAPA"
    if setting.kind == EMAIL and not _EMAIL.match(value):
        return "No parece un correo válido. Ejemplo: info@comunicados-etapa.com"
    if setting.kind == PALETTE and value not in {p["name"] for p in PALETTES}:
        return f"No existe la paleta {value}"
    return None


def save_setting(setting: Setting, value: Any) -> str | None:
    """Valida y guarda una opción, conservando el resto de la configuración.
    Devuelve el motivo del error (sin guardar nada) o None si se guardó."""
    error = validate(setting, value)
    if error:
        logger.warning("No se guarda %s: %s", setting.key or setting.label, error)
        return error
    config = load_config()
    config[setting.key] = value.strip()
    save_config(config)
    logger.info("Configuración: %s = %s", setting.key, value.strip())
    return None
