"""Servicio de Outlook con un Outlook falso (sin win32com)."""
import pytest

from logic.outlook_service import (FolderNotFound, OutlookService, is_full_path,
                                   navigate_folder, get_folder)


class _Collection:
    """Imita Folders/Items de Outlook: Count e Item(i) empezando en 1."""
    def __init__(self, items):
        self._e = list(items)
        self.Count = len(self._e)

    def Item(self, i):
        return self._e[i - 1]


class _Properties:
    """Imita PropertyAccessor: solo las carpetas ocultas tienen la marca."""
    def __init__(self, hidden):
        self._hidden = hidden

    def GetProperty(self, name):
        if not self._hidden:
            raise RuntimeError("la propiedad no existe")   # así responde Outlook
        return True


class FakeFolder:
    def __init__(self, name, *children, emails=0, item_type=0, hidden=False):
        self.Name = name
        self.DefaultItemType = item_type   # 0 = correo, 1 = calendario, 2 = contactos…
        self.PropertyAccessor = _Properties(hidden)
        self.Folders = _Collection(children)
        self.Items = _Collection([object()] * emails)
        self.FolderPath = ""

    def _set_paths(self, parent):
        self.FolderPath = f"{parent}\\{self.Name}" if parent else f"\\\\{self.Name}"
        for h in self.Folders._e:
            h._set_paths(self.FolderPath)
        return self


class Namespace:
    """Dos cuentas; la principal tiene Inbox con la estructura real de ETAPA."""
    def __init__(self):
        self.inbox = FakeFolder("Inbox",
                             FakeFolder("COMUNICADOS", emails=12),
                             FakeFolder("CONTRACT",
                                     FakeFolder("ETAPA",
                                             FakeFolder("EVENTOS"),
                                             FakeFolder("FACS", FakeFolder("AGUA"), FakeFolder("TELECOM", emails=212)),
                                             FakeFolder("2026"))))
        main = FakeFolder("csigua@emov.gob.ec", self.inbox, FakeFolder("Sent Items", emails=640),
                            FakeFolder("Calendar", emails=66, item_type=1), FakeFolder("Contacts", item_type=2),
                            FakeFolder("Quick Step Settings", hidden=True))._set_paths("")
        archive = FakeFolder("Archivo local", FakeFolder("2025", emails=3))._set_paths("")
        self.Folders = _Collection([main, archive])

    def GetDefaultFolder(self, item_type):
        assert item_type == 6
        return self.inbox


# ── Navegar ──────────────────────────────────────────────────────────────────

def test_short_path_with_or_without_inbox_case_insensitive():
    ns = Namespace()
    assert navigate_folder(ns.inbox, r"Inbox\CONTRACT\ETAPA\FACS\TELECOM").Name == "TELECOM"
    assert navigate_folder(ns.inbox, r"contract\etapa\facs\telecom").Name == "TELECOM"
    assert navigate_folder(ns.inbox, "Inbox").Name == "Inbox"


def test_missing_folder_lists_available():
    with pytest.raises(FolderNotFound) as err:
        navigate_folder(Namespace().inbox, r"Inbox\CONTRACT\ETAPA\1025")
    msg = str(err.value)
    assert 'no existe la carpeta "1025" dentro de Inbox\\CONTRACT\\ETAPA' in msg
    assert "EVENTOS, FACS, 2026" in msg


def test_full_path_in_any_account():
    ns = Namespace()
    assert is_full_path(r"\\csigua@emov.gob.ec\Inbox") and not is_full_path(r"Inbox\CONTRACT")
    assert get_folder(ns, r"\\csigua@emov.gob.ec\Inbox\CONTRACT\ETAPA\FACS\TELECOM").Name == "TELECOM"
    assert get_folder(ns, r"\\csigua@emov.gob.ec\Sent Items").Name == "Sent Items"
    assert get_folder(ns, r"\\Archivo local\2025").Name == "2025"
    assert get_folder(ns, r"Inbox\CONTRACT").Name == "CONTRACT"


def test_missing_account():
    with pytest.raises(FolderNotFound, match="csigua@emov.gob.ec, Archivo local"):
        get_folder(Namespace(), r"\\otra@cuenta\Inbox")


# ── Servicio ─────────────────────────────────────────────────────────────────

def test_accounts_and_subfolders_by_level():
    srv = OutlookService(Namespace())
    accounts = srv.accounts()
    assert [(c.name, c.path, c.level) for c in accounts] == [
        ("csigua@emov.gob.ec", r"\\csigua@emov.gob.ec", 0),
        ("Archivo local", r"\\Archivo local", 0),
    ]
    folders = srv.subfolders(r"\\csigua@emov.gob.ec")   # sin Calendar, Contacts ni carpetas ocultas
    assert [(b.name, b.level, b.has_children) for b in folders] == [("Inbox", 1, True), ("Sent Items", 1, False)]
    facs = srv.subfolders(r"Inbox\CONTRACT\ETAPA\FACS")   # también acepta la ruta corta
    telecom = next(n for n in facs if n.name == "TELECOM")
    assert telecom.count == 212 and telecom.level == 5
    assert telecom.path == r"\\csigua@emov.gob.ec\Inbox\CONTRACT\ETAPA\FACS\TELECOM"


def test_short_and_full_path_round_trip():
    srv = OutlookService(Namespace())
    full = srv.full_path(r"Inbox\CONTRACT\ETAPA\FACS\TELECOM")
    assert full == r"\\csigua@emov.gob.ec\Inbox\CONTRACT\ETAPA\FACS\TELECOM"
    assert srv.short_path(full) == r"Inbox\CONTRACT\ETAPA\FACS\TELECOM"
    assert srv.short_path(r"\\csigua@emov.gob.ec\Inbox") == "Inbox"
    # Fuera de la Bandeja de entrada principal se guarda completa
    assert srv.short_path(r"\\csigua@emov.gob.ec\Sent Items") == r"\\csigua@emov.gob.ec\Sent Items"
    assert srv.short_path(r"\\Archivo local\2025") == r"\\Archivo local\2025"
