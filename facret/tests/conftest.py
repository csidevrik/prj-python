import os
import sys
import tempfile
from pathlib import Path

# Las pruebas escriben su log en una carpeta temporal, nunca en facret/logs/facret.log.
os.environ["FACRET_LOG_FILE"] = str(Path(tempfile.gettempdir()) / "facret_pruebas" / "facret.log")
# Y su configuración también: nunca leen ni escriben %APPDATA%\FACRET\facs_config.json.
os.environ["FACRET_CONFIG_DIR"] = str(Path(tempfile.gettempdir()) / "facret_pruebas" / "config")
# Y sus datos (contratos, evidencias): nunca %APPDATA%\FACRET\data.
os.environ["FACRET_DATA_DIR"] = str(Path(tempfile.gettempdir()) / "facret_pruebas" / "data")

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
