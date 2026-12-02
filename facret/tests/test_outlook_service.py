"""Servicio de Outlook con un Outlook falso (sin win32com)."""
import pytest

from logic.outlook_service import (CarpetaNoEncontrada, OutlookService, es_ruta_completa,
                                   navegar_carpeta, obtener_carpeta)


class _Coleccion:
    """Imita Folders/Items de Outlook: Count e Item(i) empezando en 1."""
    def __init__(self, elementos):
        self._e = list(elementos)
        self.Count = len(self._e)

    def Item(self, i):
        return self._e[i - 1]


class _Propiedades:
    """Imita PropertyAccessor: solo las carpetas ocultas tienen la marca."""
    def __init__(self, oculta):
        self._oculta = oculta

    def GetProperty(self, nombre):
        if not self._oculta:
            raise RuntimeError("la propiedad no existe")   # así responde Outlook
        return True


class Carpeta:
    def __init__(self, nombre, *hijas, correos=0, tipo=0, oculta=False):
        self.Name = nombre
        self.DefaultItemType = tipo   # 0 = correo, 1 = calendario, 2 = contactos…
        self.PropertyAccessor = _Propiedades(oculta)
        self.Folders = _Coleccion(hijas)
        self.Items = _Coleccion([object()] * correos)
        self.FolderPath = ""

    def _rutas(self, padre):
        self.FolderPath = f"{padre}\\{self.Name}" if padre else f"\\\\{self.Name}"
        for h in self.Folders._e:
            h._rutas(self.FolderPath)
        return self


class Namespace:
    """Dos cuentas; la principal tiene Inbox con la estructura real de ETAPA."""
    def __init__(self):
        self.inbox = Carpeta("Inbox",
                             Carpeta("COMUNICADOS", correos=12),
                             Carpeta("CONTRACT",
                                     Carpeta("ETAPA",
                                             Carpeta("EVENTOS"),
                                             Carpeta("FACS", Carpeta("AGUA"), Carpeta("TELECOM", correos=212)),
                                             Carpeta("2026"))))
        principal = Carpeta("csigua@emov.gob.ec", self.inbox, Carpeta("Sent Items", correos=640),
                            Carpeta("Calendar", correos=66, tipo=1), Carpeta("Contacts", tipo=2),
                            Carpeta("Quick Step Settings", oculta=True))._rutas("")
        archivo = Carpeta("Archivo local", Carpeta("2025", correos=3))._rutas("")
        self.Folders = _Coleccion([principal, archivo])

    def GetDefaultFolder(self, tipo):
        assert tipo == 6
        return self.inbox


# ── Navegar ──────────────────────────────────────────────────────────────────

def test_ruta_corta_con_o_sin_inbox_y_sin_mayusculas():
    ns = Namespace()
    assert navegar_carpeta(ns.inbox, r"Inbox\CONTRACT\ETAPA\FACS\TELECOM").Name == "TELECOM"
    assert navegar_carpeta(ns.inbox, r"contract\etapa\facs\telecom").Name == "TELECOM"
    assert navegar_carpeta(ns.inbox, "Inbox").Name == "Inbox"


def test_carpeta_inexistente_explica_que_hay():
    with pytest.raises(CarpetaNoEncontrada) as err:
        navegar_carpeta(Namespace().inbox, r"Inbox\CONTRACT\ETAPA\1025")
    msg = str(err.value)
    assert 'no existe la carpeta "1025" dentro de Inbox\\CONTRACT\\ETAPA' in msg
    assert "EVENTOS, FACS, 2026" in msg


def test_ruta_completa_en_cualquier_cuenta():
    ns = Namespace()
    assert es_ruta_completa(r"\\csigua@emov.gob.ec\Inbox") and not es_ruta_completa(r"Inbox\CONTRACT")
    assert obtener_carpeta(ns, r"\\csigua@emov.gob.ec\Inbox\CONTRACT\ETAPA\FACS\TELECOM").Name == "TELECOM"
    assert obtener_carpeta(ns, r"\\csigua@emov.gob.ec\Sent Items").Name == "Sent Items"
    assert obtener_carpeta(ns, r"\\Archivo local\2025").Name == "2025"
    assert obtener_carpeta(ns, r"Inbox\CONTRACT").Name == "CONTRACT"


def test_cuenta_inexistente():
    with pytest.raises(CarpetaNoEncontrada, match="csigua@emov.gob.ec, Archivo local"):
        obtener_carpeta(Namespace(), r"\\otra@cuenta\Inbox")


# ── Servicio ─────────────────────────────────────────────────────────────────

def test_cuentas_y_subcarpetas_por_niveles():
    srv = OutlookService(Namespace())
    cuentas = srv.cuentas()
    assert [(c.nombre, c.ruta, c.nivel) for c in cuentas] == [
        ("csigua@emov.gob.ec", r"\\csigua@emov.gob.ec", 0),
        ("Archivo local", r"\\Archivo local", 0),
    ]
    bandejas = srv.subcarpetas(r"\\csigua@emov.gob.ec")   # sin Calendar, Contacts ni carpetas ocultas
    assert [(b.nombre, b.nivel, b.tiene_hijas) for b in bandejas] == [("Inbox", 1, True), ("Sent Items", 1, False)]
    facs = srv.subcarpetas(r"Inbox\CONTRACT\ETAPA\FACS")   # también acepta la ruta corta
    telecom = next(n for n in facs if n.nombre == "TELECOM")
    assert telecom.cantidad == 212 and telecom.nivel == 5
    assert telecom.ruta == r"\\csigua@emov.gob.ec\Inbox\CONTRACT\ETAPA\FACS\TELECOM"


def test_ruta_corta_y_completa_ida_y_vuelta():
    srv = OutlookService(Namespace())
    completa = srv.ruta_completa(r"Inbox\CONTRACT\ETAPA\FACS\TELECOM")
    assert completa == r"\\csigua@emov.gob.ec\Inbox\CONTRACT\ETAPA\FACS\TELECOM"
    assert srv.ruta_corta(completa) == r"Inbox\CONTRACT\ETAPA\FACS\TELECOM"
    assert srv.ruta_corta(r"\\csigua@emov.gob.ec\Inbox") == "Inbox"
    # Fuera de la Bandeja de entrada principal se guarda completa
    assert srv.ruta_corta(r"\\csigua@emov.gob.ec\Sent Items") == r"\\csigua@emov.gob.ec\Sent Items"
    assert srv.ruta_corta(r"\\Archivo local\2025") == r"\\Archivo local\2025"
