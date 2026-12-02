# =============================
# logic/logger.py
# =============================
"""
Único sistema de logging de FACRET.

Todo queda en %LOCALAPPDATA%\\FACRET\\logs\\facret.log (ruta en logic/app_paths.py) y en la
consola cuando la hay. Cada línea lleva fecha y hora; al llegar a 10 MB el archivo pasa a
facret.log.1 (se guardan 5). Si la carpeta no se puede escribir, la app sigue funcionando
sin archivo de registro: el log nunca impide que FACRET abra.
  - INFO     arranque, páginas abiertas, acciones y sus resultados
  - WARNING  algo inesperado que no detiene el trabajo
  - ERROR    fallas, con el detalle completo del error

Uso en cualquier módulo:
    from logic.logger import get_logger
    logger = get_logger(__name__)

Todos los loggers cuelgan de "facret", así que basta con configurarlo una vez.
"""
import logging
import logging.handlers
import os
import sys
import threading
from pathlib import Path

from logic.app_paths import log_file as _log_file

RAIZ = "facret"
# FACRET_LOG_FILE permite otro archivo (las pruebas lo usan para no escribir en el log real).
LOG_FILE = _log_file()
FORMATO = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
FORMATO_FECHA = "%Y-%m-%d %H:%M:%S"


class ColoredFormatter(logging.Formatter):
    """Colores solo en la consola; no modifica el registro que también va al archivo."""

    COLORS = {
        "DEBUG": "\033[36m",
        "INFO": "\033[32m",
        "WARNING": "\033[33m",
        "ERROR": "\033[31m",
        "CRITICAL": "\033[35m",
    }
    RESET = "\033[0m"

    def format(self, record):
        texto = super().format(record)
        color = self.COLORS.get(record.levelname)
        return f"{color}{texto}{self.RESET}" if color else texto


def setup_logging(level: int = logging.INFO, log_file: Path | None = None) -> logging.Logger:
    """Configura el logger raíz de FACRET una sola vez (llamarlo de nuevo no duplica nada)."""
    logger = logging.getLogger(RAIZ)
    if logger.handlers:
        return logger
    logger.setLevel(logging.DEBUG)
    logger.propagate = False

    ruta = Path(log_file) if log_file else LOG_FILE
    try:
        ruta.parent.mkdir(parents=True, exist_ok=True)
        archivo = logging.handlers.RotatingFileHandler(
            ruta, maxBytes=10 * 1024 * 1024, backupCount=5, encoding="utf-8",
        )
        archivo.setLevel(logging.DEBUG)
        archivo.setFormatter(logging.Formatter(FORMATO, datefmt=FORMATO_FECHA))
        logger.addHandler(archivo)
        file_error = None
    except OSError as ex:            # sin permiso, disco lleno…: seguir sin archivo de registro
        file_error = ex

    # El .exe no tiene consola (sys.stderr es None): solo se agrega si existe
    if sys.stderr is not None:
        consola = logging.StreamHandler()
        consola.setLevel(level)
        consola.setFormatter(ColoredFormatter(FORMATO, datefmt=FORMATO_FECHA))
        logger.addHandler(consola)
    if not logger.handlers:
        logger.addHandler(logging.NullHandler())
    if file_error:
        logger.warning("No se pudo abrir el registro %s (%s): se sigue sin archivo de registro", ruta, file_error)
    return logger


def get_logger(name: str = RAIZ) -> logging.Logger:
    """Logger hijo de "facret": get_logger(__name__) en logic/facs_manager.py → "facret.logic.facs_manager"."""
    if not name or name == RAIZ or name.startswith(RAIZ + "."):
        return logging.getLogger(name or RAIZ)
    return logging.getLogger(f"{RAIZ}.{name}")


def registrar_errores_no_atrapados() -> None:
    """Deja en el log cualquier error que nadie atrapó, también los de hilos en segundo plano."""
    logger = get_logger("errores")

    def _principal(tipo, valor, traza):
        if issubclass(tipo, KeyboardInterrupt):
            sys.__excepthook__(tipo, valor, traza)
            return
        logger.critical("Error no atrapado", exc_info=(tipo, valor, traza))

    def _hilo(args):
        if args.exc_type is SystemExit:
            return
        nombre = args.thread.name if args.thread else "?"
        logger.error("Error no atrapado en el hilo %s", nombre,
                     exc_info=(args.exc_type, args.exc_value, args.exc_traceback))

    sys.excepthook = _principal
    threading.excepthook = _hilo


# Los scripts (clasificador, carga en ETAPA) también escriben en el log sin configurar nada.
setup_logging()
