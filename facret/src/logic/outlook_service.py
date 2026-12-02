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
simples (`NodoCarpeta`), nunca objetos de Outlook. Para pruebas se inyecta un
`namespace` falso.
"""
from contextlib import contextmanager
from dataclasses import dataclass
from typing import Optional

BANDEJA_ENTRADA = 6   # olFolderInbox
TIPO_CORREO = 0       # olMailItem: DefaultItemType de las carpetas de correo


class CarpetaNoEncontrada(ValueError):
    """La ruta de Outlook pide una carpeta que no existe."""


@dataclass(frozen=True)
class NodoCarpeta:
    nombre: str
    ruta: str                 # ruta completa: \\cuenta\Inbox\CONTRACT
    cantidad: Optional[int]   # correos y otros elementos; None si no se pudo leer
    tiene_hijas: bool
    nivel: int                # 0 = cuenta, 1 = bandeja, 2…


# ── Recorrido (sin conexión propia: reciben objetos de Outlook o falsos) ─────

def _hijas(carpeta) -> list:
    """Subcarpetas directas (las colecciones COM empiezan en 1)."""
    return [carpeta.Folders.Item(i) for i in range(1, carpeta.Folders.Count + 1)]


MARCA_OCULTA = "http://schemas.microsoft.com/mapi/proptag/0x10F4000B"   # PR_ATTR_HIDDEN


def _es_oculta(carpeta) -> bool:
    """Carpetas internas de Outlook (p. ej. "Quick Step Settings"). Si la marca no existe, es visible."""
    try:
        return bool(carpeta.PropertyAccessor.GetProperty(MARCA_OCULTA))
    except Exception:
        return False


def _es_de_correo(carpeta) -> bool:
    """Carpeta de correo visible: deja fuera Calendario, Contactos, Tareas, Notas y las ocultas."""
    try:
        tipo = getattr(carpeta, "DefaultItemType", TIPO_CORREO)
    except Exception:
        tipo = TIPO_CORREO
    return tipo == TIPO_CORREO and not _es_oculta(carpeta)


def _partes(ruta: str) -> list[str]:
    return [p.strip() for p in ruta.strip().strip("\\").split("\\") if p.strip()]


def es_ruta_completa(ruta: str) -> bool:
    return ruta.strip().startswith("\\\\")


def _bajar(desde, partes: list[str], recorrido: str):
    """Baja por `partes` desde la carpeta `desde`; los nombres no distinguen mayúsculas."""
    actual = desde
    for parte in partes:
        hijas = _hijas(actual)
        encontrada = next((h for h in hijas if h.Name.lower() == parte.lower()), None)
        if encontrada is None:
            disponibles = ", ".join(h.Name for h in hijas) or "(ninguna)"
            raise CarpetaNoEncontrada(
                f'no existe la carpeta "{parte}" dentro de {recorrido}. '
                f'Carpetas disponibles: {disponibles}. Corrígela con "Editar" en Origen.'
            )
        actual, recorrido = encontrada, f"{recorrido}\\{encontrada.Name}"
    return actual


def navegar_carpeta(bandeja, ruta: str):
    """Ruta corta desde la Bandeja de entrada ("Inbox" inicial opcional)."""
    partes = _partes(ruta)
    if partes and partes[0].lower() == "inbox":
        partes = partes[1:]
    return _bajar(bandeja, partes, "Inbox")


def obtener_carpeta(namespace, ruta: str):
    """Devuelve la carpeta de Outlook para una ruta corta o completa."""
    if not es_ruta_completa(ruta):
        return navegar_carpeta(namespace.GetDefaultFolder(BANDEJA_ENTRADA), ruta)
    cuenta, *resto = _partes(ruta)
    raiz = _bajar(namespace, [cuenta], "Outlook")   # namespace.Folders = cuentas y archivos .pst
    return _bajar(raiz, resto, f"\\\\{raiz.Name}")


def acortar_ruta(ruta: str, bandeja_principal: str) -> str:
    """Ruta completa → "Inbox\\…" si está dentro de `bandeja_principal`; si no, sin cambios."""
    bandeja = bandeja_principal.rstrip("\\")
    if ruta.lower() == bandeja.lower():
        return "Inbox"
    if ruta.lower().startswith(bandeja.lower() + "\\"):
        return "Inbox" + ruta[len(bandeja):]
    return ruta


def _nodo(carpeta, ruta: str, nivel: int) -> NodoCarpeta:
    try:
        cantidad = carpeta.Items.Count
    except Exception:
        cantidad = None   # algunas carpetas especiales no dejan leer sus elementos
    try:
        tiene_hijas = any(_es_de_correo(h) for h in _hijas(carpeta))
    except Exception:
        tiene_hijas = False
    return NodoCarpeta(nombre=carpeta.Name, ruta=ruta, cantidad=cantidad, tiene_hijas=tiene_hijas, nivel=nivel)


# ── Servicio ────────────────────────────────────────────────────────────────

class OutlookService:
    def __init__(self, namespace=None):
        self._ns = namespace   # solo para pruebas; en la app cada operación se conecta sola

    @contextmanager
    def _sesion(self):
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

    def cuentas(self) -> list[NodoCarpeta]:
        """Cuentas y archivos de datos (.pst) de Outlook: la raíz del árbol."""
        with self._sesion() as ns:
            return [_nodo(c, f"\\\\{c.Name}", 0) for c in _hijas(ns)]

    def subcarpetas(self, ruta: str) -> list[NodoCarpeta]:
        """Subcarpetas de correo directas de la carpeta `ruta` (corta o completa)."""
        with self._sesion() as ns:
            completa = self._a_completa(ns, ruta)
            carpeta = obtener_carpeta(ns, completa)
            nivel = len(_partes(completa))
            return [_nodo(h, f"{completa}\\{h.Name}", nivel) for h in _hijas(carpeta) if _es_de_correo(h)]

    def ruta_completa(self, ruta: str) -> str:
        """Convierte una ruta corta (Inbox\\…) en completa (\\\\cuenta\\Inbox\\…)."""
        with self._sesion() as ns:
            return self._a_completa(ns, ruta)

    def ruta_corta(self, ruta: str) -> str:
        """Si `ruta` está dentro de la Bandeja de entrada principal, la devuelve como "Inbox\\…";
        si no (otra cuenta, Enviados…), la deja completa."""
        return acortar_ruta(ruta, self.ruta_completa("Inbox"))

    @staticmethod
    def _a_completa(ns, ruta: str) -> str:
        if es_ruta_completa(ruta):
            return "\\\\" + "\\".join(_partes(ruta))
        partes = _partes(ruta)
        if partes and partes[0].lower() == "inbox":
            partes = partes[1:]
        bandeja = ns.GetDefaultFolder(BANDEJA_ENTRADA).FolderPath.rstrip("\\")
        return "\\".join([bandeja, *partes]) if partes else bandeja
