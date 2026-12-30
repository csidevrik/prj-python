"""Validadores de los formularios de servicios (logic/validators.py)."""
import pytest

from logic import validators as v


@pytest.mark.parametrize("typed, shown", [
    ("2", "2"),
    ("2026", "2026"),
    ("20260", "2026-0"),
    ("202609", "2026-09"),
    ("2026090", "2026-09-0"),
    ("20260907", "2026-09-07"),
    ("2026-09-07", "2026-09-07"),
    ("year-18-09", "1809"),          # las letras no entran
    ("202609071234", "2026-09-07"),  # no pasa de 10 caracteres
    ("2026-", "2026"),               # al borrar el primer dígito del mes, se va el guion
])
def test_format_date_input(typed, shown):
    assert v.format_date_input(typed) == shown


def test_validate_date():
    assert v.validate_date("") is None
    assert v.validate_date("2026-09-07") is None
    assert v.validate_date("2026-09") == "Fecha incompleta (AAAA-MM-DD)"
    assert v.validate_date("2026-02-31") == "No es una fecha real"
    assert v.validate_date("2026-13-01") == "No es una fecha real"


def test_validate_date_order():
    assert v.validate_date_order("2026-09-07", "2029-09-06") is None
    assert v.validate_date_order("2026-09-07", "2026-09-07") is None
    assert v.validate_date_order("2026-09-07", "2026-09-06") is not None
    assert v.validate_date_order("2026-09-07", "") is None   # incompleta: no se compara


def test_validate_in_period():
    start, end = "2026-09-07", "2029-09-06"
    assert v.validate_in_period("2026-10-02", start, end) is None
    assert v.validate_in_period(start, start, end) is None
    assert v.validate_in_period(end, start, end) is None
    assert "Fuera del contrato" in v.validate_in_period("2026-09-06", start, end)
    assert "Fuera del contrato" in v.validate_in_period("2029-09-07", start, end)
    assert v.validate_in_period("2026-09", start, end) is None   # incompleta: no se compara


def test_normalize_code_and_digits():
    assert v.normalize_code(" hou-00013! ") == "HOU00013"
    assert v.format_digits("a1b2c3", max_len=2) == "12"


def test_clean_text():
    assert v.clean_text("  pasillo   3 ") == "pasillo 3"
    assert v.clean_text(None) == ""


def test_validate_ip():
    assert v.validate_ip("") is None
    assert v.validate_ip("190.15.20.30") is None
    assert v.validate_ip("190.15.20") is not None
    assert v.validate_ip("300.1.1.1") is not None
    assert v.format_ip_input("19a0.1,5") == "190.15"


def test_validate_vlan():
    assert v.validate_vlan("") is None
    assert v.validate_vlan("1") is None
    assert v.validate_vlan("4094") is None
    assert v.validate_vlan("0") is not None
    assert v.validate_vlan("4095") is not None


def test_validate_gps():
    assert v.validate_gps("") is None
    assert v.validate_gps("-2.9001, -79.0059") is None
    assert v.validate_gps("-2.9001") is not None
    assert v.validate_gps("95, 10") is not None
    assert v.validate_gps("a, b") is not None


def test_validate_bandwidth():
    assert v.validate_bandwidth("") is None
    assert v.validate_bandwidth("25 MBPS") is None
    assert v.validate_bandwidth("25MBPS") is None
    assert v.validate_bandwidth("2.5 gbps") is None
    assert v.validate_bandwidth("25") is not None
    assert v.validate_bandwidth("MBPS") is not None
    assert v.format_bandwidth_input("25 mbps!") == "25 MBPS"
