"""Recorrido de correos de la descarga, con correos falsos (sin Outlook)."""
from datetime import date, datetime

import pytest

from logic.facs_downloader import COPIA, SALTAR, procesar_mensajes

REMITENTE = "info@comunicados-etapa.com"


class Adjunto:
    def __init__(self, nombre, contenido="x"):
        self.FileName = nombre
        self._contenido = contenido

    def SaveAsFile(self, ruta):
        with open(ruta, "w") as f:
            f.write(self._contenido)


class Correo:
    def __init__(self, adjuntos, remitente=REMITENTE, recibido=datetime(2026, 11, 3, 9, 30)):
        self.SenderEmailAddress = remitente
        self.ReceivedTime = recibido
        self.Attachments = adjuntos


class Cita:
    """Elemento de Outlook que no es un correo: no tiene remitente."""
    Attachments = []


def _correr(tmp_path, mensajes, **kw):
    log = []
    r = procesar_mensajes(mensajes, str(tmp_path), REMITENTE, log.append, **kw)
    return r, log


def test_descarga_solo_xml_y_pdf_del_remitente(tmp_path):
    mensajes = [
        Correo([Adjunto("FAC1.xml"), Adjunto("FAC1.pdf"), Adjunto("logo.png")]),
        Correo([Adjunto("otro.xml")], remitente="spam@otro.com"),
        Cita(),
    ]
    r, _ = _correr(tmp_path, mensajes)
    assert (r.correos, r.descargados, r.saltados) == (1, 2, 0)
    assert sorted(p.name for p in tmp_path.iterdir()) == ["FAC1.pdf", "FAC1.xml"]


def test_remitente_sin_distinguir_mayusculas(tmp_path):
    r, _ = _correr(tmp_path, [Correo([Adjunto("A.XML")], remitente="INFO@Comunicados-Etapa.com")])
    assert r.descargados == 1


def test_filtro_desde_fecha(tmp_path):
    mensajes = [
        Correo([Adjunto("viejo.xml")], recibido=datetime(2026, 10, 31, 23, 59)),
        Correo([Adjunto("mismo_dia.xml")], recibido=datetime(2026, 11, 1, 0, 5)),
        Correo([Adjunto("nuevo.xml")], recibido=datetime(2026, 11, 20)),
    ]
    r, _ = _correr(tmp_path, mensajes, desde=date(2026, 11, 1))
    assert r.correos == 2
    assert sorted(p.name for p in tmp_path.iterdir()) == ["mismo_dia.xml", "nuevo.xml"]


def test_saltar_si_ya_existe(tmp_path):
    (tmp_path / "FAC1.xml").write_text("original")
    r, log = _correr(tmp_path, [Correo([Adjunto("FAC1.xml", "nuevo"), Adjunto("FAC2.xml")])], si_existe=SALTAR)
    assert (r.descargados, r.saltados) == (1, 1)
    assert (tmp_path / "FAC1.xml").read_text() == "original"
    assert any("Ya existía" in m for m in log)
    assert len(list(tmp_path.iterdir())) == 2


def test_copia_si_ya_existe_mantiene_comportamiento_anterior(tmp_path):
    (tmp_path / "FAC1.xml").write_text("original")
    r, _ = _correr(tmp_path, [Correo([Adjunto("FAC1.xml")])], si_existe=COPIA)
    assert (r.descargados, r.saltados) == (1, 0)
    nombres = [p.name for p in tmp_path.iterdir()]
    assert len(nombres) == 2 and any(n.startswith("FAC1_") for n in nombres)


def test_opcion_si_existe_invalida(tmp_path):
    with pytest.raises(ValueError):
        _correr(tmp_path, [], si_existe="borrar")
