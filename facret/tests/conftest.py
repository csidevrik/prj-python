import os
import sys
import tempfile
from pathlib import Path

# Las pruebas escriben su log en una carpeta temporal, nunca en facret/logs/facret.log.
os.environ["FACRET_LOG_FILE"] = str(Path(tempfile.gettempdir()) / "facret_pruebas" / "facret.log")

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
