"""Recorrido de correos de la descarga, con correos falsos (sin Outlook)."""
from datetime import date, datetime

import pytest

from logic.facs_downloader import COPY, SKIP, process_messages

SENDER = "info@comunicados-etapa.com"


class FakeAttachment:
    def __init__(self, name, content="x"):
        self.FileName = name
        self._content = content

    def SaveAsFile(self, path):
        with open(path, "w") as f:
            f.write(self._content)


class FakeMail:
    def __init__(self, attachments, sender=SENDER, received=datetime(2026, 11, 3, 9, 30)):
        self.SenderEmailAddress = sender
        self.ReceivedTime = received
        self.Attachments = attachments


class FakeAppointment:
    """Elemento de Outlook que no es un correo: no tiene remitente."""
    Attachments = []


def _run(tmp_path, messages, **kw):
    log = []
    r = process_messages(messages, str(tmp_path), SENDER, log.append, **kw)
    return r, log


def test_downloads_only_xml_and_pdf_from_sender(tmp_path):
    messages = [
        FakeMail([FakeAttachment("FAC1.xml"), FakeAttachment("FAC1.pdf"), FakeAttachment("logo.png")]),
        FakeMail([FakeAttachment("otro.xml")], sender="spam@otro.com"),
        FakeAppointment(),
    ]
    r, _ = _run(tmp_path, messages)
    assert (r.emails, r.downloaded, r.skipped) == (1, 2, 0)
    assert sorted(p.name for p in tmp_path.iterdir()) == ["FAC1.pdf", "FAC1.xml"]


def test_sender_case_insensitive(tmp_path):
    r, _ = _run(tmp_path, [FakeMail([FakeAttachment("A.XML")], sender="INFO@Comunicados-Etapa.com")])
    assert r.downloaded == 1


def test_since_date_filter(tmp_path):
    messages = [
        FakeMail([FakeAttachment("viejo.xml")], received=datetime(2026, 10, 31, 23, 59)),
        FakeMail([FakeAttachment("mismo_dia.xml")], received=datetime(2026, 11, 1, 0, 5)),
        FakeMail([FakeAttachment("nuevo.xml")], received=datetime(2026, 11, 20)),
    ]
    r, _ = _run(tmp_path, messages, since=date(2026, 11, 1))
    assert r.emails == 2
    assert sorted(p.name for p in tmp_path.iterdir()) == ["mismo_dia.xml", "nuevo.xml"]


def test_skip_if_already_exists(tmp_path):
    (tmp_path / "FAC1.xml").write_text("original")
    r, log = _run(tmp_path, [FakeMail([FakeAttachment("FAC1.xml", "nuevo"), FakeAttachment("FAC2.xml")])], if_exists=SKIP)
    assert (r.downloaded, r.skipped) == (1, 1)
    assert (tmp_path / "FAC1.xml").read_text() == "original"
    assert any("Ya existía" in m for m in log)
    assert len(list(tmp_path.iterdir())) == 2


def test_copy_if_exists_keeps_previous_behavior(tmp_path):
    (tmp_path / "FAC1.xml").write_text("original")
    r, _ = _run(tmp_path, [FakeMail([FakeAttachment("FAC1.xml")])], if_exists=COPY)
    assert (r.downloaded, r.skipped) == (1, 0)
    names = [p.name for p in tmp_path.iterdir()]
    assert len(names) == 2 and any(n.startswith("FAC1_") for n in names)


def test_invalid_if_exists_option(tmp_path):
    with pytest.raises(ValueError):
        _run(tmp_path, [], if_exists="borrar")
