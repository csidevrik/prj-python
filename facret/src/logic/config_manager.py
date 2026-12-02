# =============================
# logic/config_manager.py
# =============================
"""
Configuración de FACRET: un archivo JSON en %APPDATA%\\FACRET\\facs_config.json.

Vive FUERA del programa: actualizar o reinstalar FACRET no la borra, y la ruta es la
misma en todas las PCs. Se edita solo desde la pantalla Configuración; la app nunca
queda inútil por culpa de este archivo:

- Guardado seguro: se escribe primero un archivo temporal y luego se cambia de golpe
  (os.replace). Si la PC se apaga a mitad, el archivo anterior sigue entero. Antes de
  cada guardado queda una copia de la versión anterior: facs_config.json.bak.
- Lectura segura: si el archivo está dañado (no es un JSON válido), se aparta como
  facs_config.dañado-AAAAMMDD-HHMMSS.json (no se borra), se recupera la copia .bak
  (o, si tampoco sirve, los valores por defecto) y queda un aviso en config_problem()
  para que la app lo muestre al arrancar.
- Los valores que falten se completan con DEFAULT_CONFIG.
- Migración: la primera vez, si existe la configuración vieja dentro del proyecto
  (src/config/facs_config.json), se copia aquí. La vieja no se borra.

FACRET_CONFIG_DIR permite otra carpeta; solo para pruebas (como FACRET_LOG_FILE).
"""
import json
import os
import shutil
import tempfile
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict

from logic.logger import get_logger

logger = get_logger(__name__)

FILE_NAME = "facs_config.json"


def _config_dir() -> Path:
    override = os.environ.get("FACRET_CONFIG_DIR")
    if override:
        return Path(override)
    appdata = os.environ.get("APPDATA")
    return (Path(appdata) if appdata else Path.home() / "AppData" / "Roaming") / "FACRET"


CONFIG_PATH = _config_dir() / FILE_NAME
LEGACY_PATH = Path(__file__).parent.parent / "config" / FILE_NAME   # ubicación anterior (dentro del proyecto)

# Sin datos personales (R9): este archivo se publica en GitHub y quedará dentro del .exe.
DEFAULT_CONFIG = {
    "carpeta_outlook": r"Inbox\CONTRACT\ETAPA\FACS",
    "correo_remitente": "info@comunicados-etapa.com",
    "correo_destinatario": "",
    "carpeta_guardar": r"D:\Facturas_ETAPA",
    "carpeta_trabajo": "",
}

_problem: str | None = None    # aviso para el usuario si hubo que recuperar la configuración
_unreadable = False            # el archivo existe pero Windows no deja leerlo: no se guarda encima


# ── API pública ─────────────────────────────────────────────────────────────

def load_config() -> Dict[str, Any]:
    """La configuración completa. Nunca falla: si el archivo está dañado, lo recupera."""
    global _problem, _unreadable
    _migrate_legacy()
    if not CONFIG_PATH.exists():
        return dict(DEFAULT_CONFIG)
    try:
        data = _read_with_retry(CONFIG_PATH)
        _unreadable = False
    except ValueError as ex:          # JSON inválido o no es un objeto {…}
        data = _recover_damaged(ex)
    except OSError as ex:             # bloqueado o sin permiso: NO está dañado, no se toca
        _unreadable = True
        data = _try_read(_backup_path()) or {}
        _problem = (f"No se pudo leer la configuración ({ex}). Se usa la copia de seguridad "
                    f"y no se guardarán cambios hasta reiniciar FACRET.")
        logger.error("No se pudo leer %s: %s", CONFIG_PATH, ex)
    return {**DEFAULT_CONFIG, **data}


def save_config(config: Dict[str, Any]) -> None:
    """Guarda la configuración completa de forma segura (ver el docstring del módulo)."""
    if not isinstance(config, dict):
        raise TypeError("La configuración debe ser un diccionario")
    if _unreadable:
        logger.error("No se guarda la configuración: el archivo actual no se pudo leer")
        return
    _write(config)


def get_value(key: str, default: Any = None) -> Any:
    """Obtiene un valor específico de la configuración."""
    return load_config().get(key, default)


def set_value(key: str, value: Any) -> None:
    """Establece un valor específico y lo guarda."""
    config = load_config()
    config[key] = value
    save_config(config)


def config_problem() -> str | None:
    """Aviso para mostrar en pantalla si al leer hubo que recuperar la configuración; si no, None."""
    return _problem


# ── Lectura ─────────────────────────────────────────────────────────────────

def _backup_path() -> Path:
    return CONFIG_PATH.with_name(FILE_NAME + ".bak")


def _read(path: Path) -> dict:
    """Contenido del JSON. ValueError si está dañado o no es un objeto; OSError si no se puede abrir."""
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, dict):
        raise ValueError("el archivo no contiene un objeto JSON {…}")
    return data


def _read_with_retry(path: Path, attempts: int = 3) -> dict:
    """Otro proceso (antivirus, otra ventana de FACRET guardando) puede tenerlo abierto un instante."""
    for n in range(attempts):
        try:
            return _read(path)
        except OSError:
            if n == attempts - 1:
                raise
            time.sleep(0.1)


def _try_read(path: Path) -> dict | None:
    try:
        return _read(path)
    except (OSError, ValueError):
        return None


def _recover_damaged(error: Exception) -> dict:
    """Aparta el archivo dañado, recupera la copia .bak (o los valores por defecto) y lo deja escrito."""
    global _problem
    damaged = CONFIG_PATH.with_name(f"facs_config.dañado-{datetime.now():%Y%m%d-%H%M%S}.json")
    try:
        os.replace(CONFIG_PATH, damaged)
    except FileNotFoundError:          # otro hilo ya lo recuperó en este instante
        return _try_read(CONFIG_PATH) or {}
    backup = _try_read(_backup_path())
    data = backup if backup is not None else {}
    _write({**DEFAULT_CONFIG, **data})
    source = "la copia de seguridad anterior" if backup is not None else "los valores por defecto"
    if isinstance(error, json.JSONDecodeError):
        reason = f"error de formato en la línea {error.lineno}, columna {error.colno}"
    else:
        reason = str(error)
    _problem = (f"La configuración estaba dañada ({reason}). Se recuperó {source}. "
                f"El archivo dañado quedó guardado como {damaged.name}, en {damaged.parent}.")
    logger.error("Configuración dañada: %s. Recuperada desde %s; el archivo dañado quedó en %s",
                 error, source, damaged)
    return data


def _migrate_legacy() -> None:
    """Primera vez: copia la configuración vieja del proyecto, si existe y es válida."""
    if CONFIG_PATH.exists() or not LEGACY_PATH.exists():
        return
    data = _try_read(LEGACY_PATH)
    if data is None:
        logger.warning("La configuración anterior %s no es válida; no se copia", LEGACY_PATH)
        return
    _write(data)
    logger.info("Configuración copiada de %s a %s (la original no se borra)", LEGACY_PATH, CONFIG_PATH)


# ── Escritura ───────────────────────────────────────────────────────────────

def _write(config: dict) -> None:
    # Si algún valor no se puede guardar, falla aquí, antes de tocar ningún archivo.
    text = json.dumps(config, indent=2, ensure_ascii=False)
    CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    if _try_read(CONFIG_PATH) is not None:           # solo se respalda una versión válida
        shutil.copy2(CONFIG_PATH, _backup_path())
    fd, tmp = tempfile.mkstemp(dir=CONFIG_PATH.parent, prefix=".facs_config.", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())                     # en el disco, no solo en memoria
        _replace_with_retry(tmp, CONFIG_PATH)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


def _replace_with_retry(src: str, dst: Path, attempts: int = 5) -> None:
    """En Windows el cambio falla si otro proceso lee el archivo en ese instante: se reintenta."""
    for n in range(attempts):
        try:
            os.replace(src, dst)
            return
        except PermissionError:
            if n == attempts - 1:
                raise
            time.sleep(0.1)
