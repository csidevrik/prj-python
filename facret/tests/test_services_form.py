"""Guardado y validación de los formularios de servicios (components/services_form.py).

Se arman sin ventana: los controles de Flet no necesitan una página para guardar sus valores.
"""
import json

import pytest

from components.services_form import DatosForm, HousingForm, InternetForm
from logic.services_manager import ServicesManager


@pytest.fixture
def manager(tmp_path):
    return ServicesManager(str(tmp_path / "servicios.json"))


def _saved_services(manager):
    with open(manager.ruta_servicios, encoding="utf-8") as f:
        return json.load(f)["servicios"]


def test_housing_saves_with_clean_values(manager):
    messages = []
    form = HousingForm(manager, messages.append, lambda: None)
    form.cod_serv.value = "HOU00013"
    form.grupo.value = "G4"
    form.fecha_inicio.value = "2026-10-02"
    form.fecha_fin.value = "2029-09-06"
    form.ubicacion.value = "  DATA CENTER   ETAPA "
    form.rack.value = "pasillo 3 "
    form.u_fisica.value = "3"

    form._guardar(None)

    assert messages == ["HOUSING HOU00013 agregado"]
    saved = _saved_services(manager)[0]
    assert saved["detalles"] == {"ubicacion": "DATA CENTER ETAPA", "rack": "pasillo 3", "u_fisica": 3}
    assert form.cod_serv.value == ""        # el formulario queda limpio para el siguiente


def test_housing_without_required_fields_shows_errors_and_does_not_save(manager):
    form = HousingForm(manager, lambda m: None, lambda: None)

    form._guardar(None)

    assert form.status.visible
    assert form.cod_serv.error_text == "Obligatorio"
    assert form.fecha_inicio.error_text == "Obligatorio"
    assert form.grupo._error
    assert manager.servicios == []


def test_invalid_incomplete_date_is_rejected(manager):
    form = HousingForm(manager, lambda m: None, lambda: None)
    form.cod_serv.value = "HOU1"
    form.grupo.value = "G4"
    form.fecha_inicio.value = "2026-10"

    form._guardar(None)

    assert form.fecha_inicio.error_text == "Fecha incompleta (AAAA-MM-DD)"
    assert manager.servicios == []


def test_end_before_start_and_out_of_contract_are_rejected(manager):
    form = HousingForm(manager, lambda m: None, lambda: None)
    form.cod_serv.value = "HOU1"
    form.grupo.value = "G4"
    form.fecha_inicio.value = "2026-10-02"
    form.fecha_fin.value = "2026-10-01"
    form._guardar(None)
    assert form.fecha_fin.error_text == "La fecha fin es anterior a la de inicio"

    form.fecha_fin.value = "2029-09-07"
    form._guardar(None)
    assert "Fuera del contrato" in form.fecha_fin.error_text
    form.fecha_inicio.value = "2026-09-06"
    form._guardar(None)
    assert "Fuera del contrato" in form.fecha_inicio.error_text
    assert manager.servicios == []


def test_duplicate_code_is_reported(manager):
    form = HousingForm(manager, lambda m: None, lambda: None)
    for _ in range(2):
        form.cod_serv.value = "HOU1"
        form.grupo.value = "G4"
        form.fecha_inicio.value = "2026-10-02"
        form._guardar(None)
    assert form.status.visible and "ya existe" in form.status.value
    assert len(manager.servicios) == 1


def test_failed_write_is_reported_and_can_be_retried(tmp_path):
    # La "carpeta" del archivo es en realidad un archivo: no se puede escribir
    blocker = tmp_path / "bloqueo"
    blocker.write_text("x")
    manager = ServicesManager(str(blocker / "servicios.json"))
    form = HousingForm(manager, lambda m: None, lambda: None)
    form.cod_serv.value = "HOU1"
    form.grupo.value = "G4"
    form.fecha_inicio.value = "2026-10-02"

    form._guardar(None)

    assert form.status.visible and "Error guardando" in form.status.value
    assert manager.servicios == []          # lo agregado en memoria se descartó


def test_internet_validates_ip_gps_and_bandwidth(manager):
    form = InternetForm(manager, lambda m: None, lambda: None)
    form.cod_serv.value = "I1"
    form.grupo.value = "G1"
    form.fecha_inicio.value = "2026-09-07"
    form.agencia.value = "CAPULISPAMBA"
    form.ip_publica.value = "190.15.20"
    form.gps.value = "-2.9"
    form.bandwidth.value = "25"

    form._guardar(None)

    assert form.ip_publica.error_text and form.gps.error_text and form.bandwidth.error_text
    assert manager.servicios == []

    form.ip_publica.value = "190.15.20.30"
    form.gps.value = "-2.9001, -79.0059"
    form.bandwidth.value = "25 MBPS"
    form._guardar(None)
    detalles = _saved_services(manager)[0]["detalles"]
    assert detalles["ip_publica"] == "190.15.20.30" and detalles["agencia"] == "CAPULISPAMBA"
    assert manager.get_pendientes() == []


def test_datos_requires_extremo_a_and_validates_vlan(manager):
    form = DatosForm(manager, lambda m: None, lambda: None)
    form.cod_serv.value = "RDD1"
    form.grupo.value = "G4"
    form.fecha_inicio.value = "2026-10-02"
    form.extremo_a_vlan.value = "5000"

    form._guardar(None)

    assert form.extremo_a_ubicacion.error_text == "Obligatorio"
    assert form.extremo_a_vlan.error_text == "VLAN entre 1 y 4094"
    assert manager.servicios == []
