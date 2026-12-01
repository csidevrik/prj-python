# =============================
# main.py
# =============================
from logic.logger import get_logger, registrar_errores_no_atrapados, LOG_FILE
from gui import run_drive_gui

registrar_errores_no_atrapados()
get_logger("main").info("FACRET iniciando - log en %s", LOG_FILE)

run_drive_gui()
