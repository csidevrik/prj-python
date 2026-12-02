# =============================
# logic/outlook_service.py
# =============================
"""
Servicio de Outlook: el único lugar de la app que recorre las carpetas de Outlook.

Lo usan la descarga de facturas y el selector de carpetas. Más adelante lo usarán
el clasificador (hoy tiene su propia conexión en outlook_reader.py) y el envío de
notificaciones por correo.

Rutas que entiende:
  - Corta, dentro de la Bandeja de entrada de la cuenta principal: "Inbox\\CONTRACT\\ETAPA\\FACS"
    (el "Inbox" inicial es opcional). Es el formato que ya usa la configuración.
  - Completa, desde la cuenta: "\\\\csigua@emov.gob.ec\\Inbox\\CONTRACT" (igual que
    FolderPath de Outlook). Sirve para cualquier cuenta o bandeja (Enviados, Archivo…).

COM y los hilos: los objetos de Outlook solo valen en el hilo donde se crearon. Por
eso cada operación pública abre su propia conexión (`_sesion`) y devuelve datos
simples (`FolderNode`), nunca objetos de Outlook. Para pruebas se inyecta un
`namespace` falso.
"""
from contextlib import contextmanager
from dataclasses import dataclass
from typing import Optional

INBOX = 6   # olFolderInbox
MAIL_ITEM_TYPE = 0       # olMailItem: DefaultItemType de las carpetas de correo


class FolderNotFound(ValueError):
    """La ruta de Outlook pide una carpeta que no existe."""


@dataclass(frozen=True)
class FolderNode:
    name: str
    path: str                 # ruta completa: \\cuenta\Inbox\CONTRACT
    count: Optional[int]   # correos y otros elementos; None si no se pudo leer
    has_children: bool
    level: int                # 0 = cuenta, 1 = bandeja, 2…


# ── Recorrido (sin conexión propia: reciben objetos de Outlook o falsos) ─────

def _children(folder) -> list:
    """Subcarpetas directas (las colecciones COM empiezan en 1)."""
    return [folder.Folders.Item(i) for i in range(1, folder.Folders.Count + 1)]


HIDDEN_FLAG = "http://schemas.microsoft.com/mapi/proptag/0x10F4000B"   # PR_ATTR_HIDDEN


def _is_hidden(folder) -> bool:
    """Carpetas internas de Outlook (p. ej. "Quick Step Settings"). Si la marca no existe, es visible."""
    try:
        return bool(folder.PropertyAccessor.GetProperty(HIDDEN_FLAG))
    except Exception:
        return False


def _is_mail_folder(folder) -> bool:
    """Carpeta de correo visible: deja fuera Calendario, Contactos, Tareas, Notas y las ocultas."""
    try:
        item_type = getattr(folder, "DefaultItemType", MAIL_ITEM_TYPE)
    except Exception:
        item_type = MAIL_ITEM_TYPE
    return item_type == MAIL_ITEM_TYPE and not _is_hidden(folder)


def _parts(path: str) -> list[str]:
    return [p.strip() for p in path.strip().strip("\\").split("\\") if p.strip()]


def is_full_path(path: str) -> bool:
    return path.strip().startswith("\\\\")


def _descend(start, parts: list[str], walked: str):
    """Baja por `partes` desde la carpeta `desde`; los nombres no distinguen mayúsculas."""
    current = start
    for part in parts:
        children = _children(current)
        found = next((h for h in children if h.Name.lower() == part.lower()), None)
        if found is None:
            available = ", ".join(h.Name for h in children) or "(ninguna)"
            raise FolderNotFound(
                f'no existe la carpeta "{part}" dentro de {walked}. '
                f'Carpetas disponibles: {available}. Corrígela con "Editar" en Origen.'
            )
        current, walked = found, f"{walked}\\{found.Name}"
    return current


def navigate_folder(inbox, path: str):
    """Ruta corta desde la Bandeja de entrada ("Inbox" inicial opcional)."""
    parts = _parts(path)
    if parts and parts[0].lower() == "inbox":
        parts = parts[1:]
    return _descend(inbox, parts, "Inbox")


def get_folder(namespace, path: str):
    """Devuelve la carpeta de Outlook para una ruta corta o completa."""
    if not is_full_path(path):
        return navigate_folder(namespace.GetDefaultFolder(INBOX), path)
    account, *rest = _parts(path)
    root = _descend(namespace, [account], "Outlook")   # namespace.Folders = cuentas y archivos .pst
    return _descend(root, rest, f"\\\\{root.Name}")


def shorten_path(path: str, main_inbox: str) -> str:
    """Ruta completa → "Inbox\\…" si está dentro de `bandeja_principal`; si no, sin cambios."""
    inbox = main_inbox.rstrip("\\")
    if path.lower() == inbox.lower():
        return "Inbox"
    if path.lower().startswith(inbox.lower() + "\\"):
        return "Inbox" + path[len(inbox):]
    return path


def _node(folder, path: str, level: int) -> FolderNode:
    try:
        count = folder.Items.Count
    except Exception:
        count = None   # algunas carpetas especiales no dejan leer sus elementos
    try:
        has_children = any(_is_mail_folder(h) for h in _children(folder))
    except Exception:
        has_children = False
    return FolderNode(name=folder.Name, path=path, count=count, has_children=has_children, level=level)


# ── Servicio ────────────────────────────────────────────────────────────────

class OutlookService:
    def __init__(self, namespace=None):
        self._ns = namespace   # solo para pruebas; en la app cada operación se conecta sola

    @contextmanager
    def _session(self):
        if self._ns is not None:
            yield self._ns
            return
        import pythoncom
        import win32com.client
        pythoncom.CoInitialize()
        try:
            yield win32com.client.Dispatch("Outlook.Application").GetNamespace("MAPI")
        finally:
            pythoncom.CoUninitialize()

    def accounts(self) -> list[FolderNode]:
        """Cuentas y archivos de datos (.pst) de Outlook: la raíz del árbol."""
        with self._session() as ns:
            return [_node(c, f"\\\\{c.Name}", 0) for c in _children(ns)]

    def subfolders(self, path: str) -> list[FolderNode]:
        """Subcarpetas de correo directas de la carpeta `ruta` (corta o completa)."""
        with self._session() as ns:
            full = self._to_full(ns, path)
            folder = get_folder(ns, full)
            level = len(_parts(full))
            return [_node(h, f"{full}\\{h.Name}", level) for h in _children(folder) if _is_mail_folder(h)]

    def full_path(self, path: str) -> str:
        """Convierte una ruta corta (Inbox\\…) en completa (\\\\cuenta\\Inbox\\…)."""
        with self._session() as ns:
            return self._to_full(ns, path)

    def short_path(self, path: str) -> str:
        """Si `ruta` está dentro de la Bandeja de entrada principal, la devuelve como "Inbox\\…";
        si no (otra cuenta, Enviados…), la deja completa."""
        return shorten_path(path, self.full_path("Inbox"))

    @staticmethod
    def _to_full(ns, path: str) -> str:
        if is_full_path(path):
            return "\\\\" + "\\".join(_parts(path))
        parts = _parts(path)
        if parts and parts[0].lower() == "inbox":
            parts = parts[1:]
        inbox = ns.GetDefaultFolder(INBOX).FolderPath.rstrip("\\")
        return "\\".join([inbox, *parts]) if parts else inbox
