# =============================
# config/settings_schema.py
# =============================
"""
Lista de las opciones que se pueden cambiar en Configuración (al estilo de VS Code).

La pantalla no se programa opción por opción: recorre esta lista y dibuja cada
una según su tipo (`kind`). Para agregar una opción: una línea en SETTINGS y, si
su tipo es nuevo, su validación en logic/settings.py y su editor en
components/settings_panel.py.

Las claves (`key`) son las de facs_config.json y siguen en español (R12): las
leen también Download FACS y la barra de carpeta de trabajo.
"""
from dataclasses import dataclass

# Tipos de opción
FOLDER = "folder"                   # carpeta del disco: se elige con el explorador de Windows
OUTLOOK_FOLDER = "outlook_folder"   # carpeta de Outlook: se elige en el árbol de Outlook
EMAIL = "email"                     # dirección de correo: se escribe en un diálogo
PALETTE = "palette"                 # paleta de colores: tarjetas
CONFIG_FILE = "config_file"         # dónde está el archivo de configuración: solo se muestra


@dataclass(frozen=True)
class Setting:
    key: str            # clave en facs_config.json ("" si no se guarda, p. ej. CONFIG_FILE)
    label: str          # nombre en pantalla
    kind: str           # uno de los tipos de arriba
    group: str          # uno de GROUPS
    description: str = ""


# (nombre del grupo, ícono en components/icon.py), en el orden en que se muestran
GROUPS = [
    ("Datos", "database"),
    ("Outlook", "mail"),
    ("Apariencia", "symbol-color"),
]

SETTINGS = [
    Setting("carpeta_trabajo", "Carpeta de trabajo", FOLDER, "Datos",
            "Facturas y retenciones que procesa Gestión FACS. Es la misma de la barra de arriba."),
    Setting("", "Archivo de configuración", CONFIG_FILE, "Datos",
            "Se cambia solo desde esta pantalla. Cada cambio deja una copia de seguridad (.bak)."),
    Setting("carpeta_outlook", "Carpeta de correo", OUTLOOK_FOLDER, "Outlook",
            "Carpeta de Outlook donde llegan las facturas de ETAPA."),
    Setting("correo_remitente", "Remitente", EMAIL, "Outlook",
            "Solo se descargan los correos enviados desde esta dirección."),
    Setting("paleta", "Paleta de colores", PALETTE, "Apariencia",
            "El color primario afecta botones, íconos activos y selecciones."),
]


def setting_by_key(key: str) -> Setting:
    """La opción con esa clave (KeyError si no existe)."""
    for setting in SETTINGS:
        if setting.key == key:
            return setting
    raise KeyError(f"Opción desconocida: {key!r}. Agrégala en config/settings_schema.py")
