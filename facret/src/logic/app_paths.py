# =============================
# logic/app_paths.py
# =============================
"""
Dónde guarda FACRET cada cosa. Es el ÚNICO lugar que decide rutas de escritura;
el resto del código las pide aquí (R13).

Sigue la convención de Windows (como VS Code o Windows Terminal): la carpeta del
programa es de solo lectura —en un .exe instalado no se puede escribir ahí, y al
actualizar se reemplaza—, así que lo que la app escribe va en la carpeta del usuario:

    %APPDATA%\\FACRET\\                    (Roaming: datos del usuario)
        facs_config.json                   configuración (logic/config_manager.py)
        data\\agencias.json                 catálogo de agencias
        data\\contracts\\*.json              contratos (se editan desde Contratos ETAPA)
        data\\informes\\cargas\\              evidencias de la carga en Pago Empresas
    %LOCALAPPDATA%\\FACRET\\                 (Local: propio de esta PC)
        logs\\facret.log                    registro (logic/logger.py), rota a los 10 MB
        etapa_estado.json                  estado de una carga en Pago Empresas en curso

La primera vez, los datos que ya existían dentro del proyecto (`facret/data/...`) se
COPIAN aquí con seed_from_project(); los originales no se borran.

Variables de entorno, solo para pruebas y vistas previas (nunca tocan las carpetas reales):
    FACRET_CONFIG_DIR, FACRET_DATA_DIR, FACRET_LOG_FILE

Este módulo no importa el logger (el logger lo usa a él).
"""
import os
import shutil
from pathlib import Path

APP_NAME = "FACRET"

# Raíz del proyecto (facret/): solo para encontrar los datos de la ubicación anterior
PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _windows_folder(variable: str, fallback: str) -> Path:
    value = os.environ.get(variable)
    return Path(value) if value else Path.home() / "AppData" / fallback


def config_dir() -> Path:
    """Carpeta de la configuración: %APPDATA%\\FACRET."""
    override = os.environ.get("FACRET_CONFIG_DIR")
    return Path(override) if override else _windows_folder("APPDATA", "Roaming") / APP_NAME


def data_dir() -> Path:
    """Carpeta de los datos que la app escribe: %APPDATA%\\FACRET\\data."""
    override = os.environ.get("FACRET_DATA_DIR")
    return Path(override) if override else _windows_folder("APPDATA", "Roaming") / APP_NAME / "data"


def log_file() -> Path:
    """Archivo de registro: %LOCALAPPDATA%\\FACRET\\logs\\facret.log."""
    override = os.environ.get("FACRET_LOG_FILE")
    if override:
        return Path(override)
    return _windows_folder("LOCALAPPDATA", "Local") / APP_NAME / "logs" / "facret.log"


def etapa_state_file() -> Path:
    """Estado de la carga en Pago Empresas en curso (orden y lotes guardados), propio de esta
    PC: %LOCALAPPDATA%\\FACRET\\etapa_estado.json (ya estaba aquí antes de este módulo)."""
    return _windows_folder("LOCALAPPDATA", "Local") / APP_NAME / "etapa_estado.json"


def etapa_loads_dir() -> Path:
    """Carpeta de la carga en Pago Empresas (evidencias, reportes carga_*.csv y registros
    ejecucion_*.log): %APPDATA%\\FACRET\\data\\informes\\cargas."""
    return seed_from_project("informes/cargas")


def seed_from_project(relative: str) -> Path:
    """Ruta `relative` dentro de data_dir(). Si todavía no existe ahí pero sí en la
    ubicación anterior (facret/data/<relative>), la copia (archivo o carpeta completa)
    sin borrar el original. Devuelve la ruta nueva exista o no."""
    target = data_dir() / relative
    source = PROJECT_ROOT / "data" / relative
    if not target.exists() and source.exists():
        target.parent.mkdir(parents=True, exist_ok=True)
        if source.is_dir():
            shutil.copytree(source, target)
        else:
            shutil.copy2(source, target)
    return target
