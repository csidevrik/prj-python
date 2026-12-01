import logging
import sys
import threading

import pytest

from logic import facs_manager
from logic.logger import ColoredFormatter, get_logger, registrar_errores_no_atrapados


class _Captura(logging.Handler):
    def __init__(self):
        super().__init__(logging.DEBUG)
        self.registros: list[logging.LogRecord] = []

    def emit(self, record):
        self.registros.append(record)


@pytest.fixture
def captura():
    """Escucha el logger raíz "facret", que es donde llega todo lo que se escribe en facret.log."""
    handler = _Captura()
    raiz = logging.getLogger("facret")
    raiz.addHandler(handler)
    yield handler
    raiz.removeHandler(handler)


def test_los_loggers_de_los_modulos_cuelgan_de_facret():
    assert get_logger("logic.facs_manager").name == "facret.logic.facs_manager"
    assert get_logger("facret.gui").name == "facret.gui"
    assert get_logger().name == "facret"


def test_un_mensaje_de_un_modulo_llega_al_archivo(captura):
    get_logger("pages.prueba").warning("carpeta inexistente")
    assert [(r.name, r.levelname, r.getMessage()) for r in captura.registros] == [
        ("facret.pages.prueba", "WARNING", "carpeta inexistente")]


def test_facs_manager_sin_pagina_escribe_en_el_log(captura):
    facs_manager._log("Procesados 3 XML", None)
    assert captura.registros[-1].getMessage() == "Procesados 3 XML"


def test_facs_manager_con_pagina_entrega_el_mensaje_a_la_pagina():
    vistos = []
    facs_manager._log("Renombrados: 2", vistos.append)
    assert vistos == ["Renombrados: 2"]


def test_error_en_un_hilo_queda_en_el_log(captura):
    antes = (sys.excepthook, threading.excepthook)
    try:
        registrar_errores_no_atrapados()
        hilo = threading.Thread(target=lambda: 1 / 0, name="hilo_prueba")
        hilo.start()
        hilo.join()
    finally:
        sys.excepthook, threading.excepthook = antes
    errores = [r for r in captura.registros if r.levelname == "ERROR"]
    assert errores and "hilo_prueba" in errores[0].getMessage()
    assert errores[0].exc_info[0] is ZeroDivisionError


def test_los_colores_de_consola_no_ensucian_el_archivo():
    registro = logging.LogRecord("facret", logging.ERROR, __file__, 1, "falla", None, None)
    ColoredFormatter("%(levelname)s %(message)s").format(registro)
    assert registro.levelname == "ERROR"
