"""Proveedores, contratos y ubicaciones (modelo v2): gestor, formularios y validadores nuevos."""
import json

import pytest

from components.catalog_forms import ContratoForm, ProveedorForm, UbicacionForm
from logic import validators as val
from logic.services_manager import ServicesManager


@pytest.fixture
def manager(tmp_path):
    return ServicesManager(str(tmp_path / "servicios.json"))


def _saved(manager) -> dict:
    with open(manager.ruta_servicios, encoding="utf-8") as f:
        return json.load(f)


# ── Gestor ─────────────────────────────────────────────────────────────────

def test_new_file_starts_with_empty_catalogs(manager):
    assert manager.proveedores == manager.contratos == manager.ubicaciones == []


def test_old_file_without_catalogs_loads_them_empty(tmp_path):
    path = tmp_path / "servicios.json"
    path.write_text(json.dumps({"metadata": {}, "servicios": []}), encoding="utf-8")

    manager = ServicesManager(str(path))

    assert manager.proveedores == manager.contratos == manager.ubicaciones == []


def test_provider_ids_are_sequential_and_duplicates_rejected(manager):
    assert manager.add_proveedor("ETAPA EP", ruc="1234567890001")[0]
    assert manager.add_proveedor("Otra Empresa")[0]
    assert [p["id"] for p in manager.proveedores] == ["PRV001", "PRV002"]

    ok, msg = manager.add_proveedor("  etapa   ep ")          # misma razón social
    assert not ok and "ya existe" in msg
    ok, msg = manager.add_proveedor("Tercera", ruc="1234567890001")   # mismo RUC
    assert not ok and "RUC" in msg
    assert len(manager.proveedores) == 2


def test_contract_requires_existing_provider_and_valid_dates(manager):
    ok, msg = manager.add_contrato("RE-1", "2026-09-07", "2029-09-06", "PRV999")
    assert not ok and "proveedor" in msg

    manager.add_proveedor("ETAPA EP")
    ok, msg = manager.add_contrato("RE-1", "2029-09-06", "2026-09-07", "PRV001")
    assert not ok and "anterior" in msg

    assert manager.add_contrato("RE-1", "2026-09-07", "2029-09-06", "PRV001", monto=100.5)[0]
    ok, msg = manager.add_contrato("RE-1", "2026-09-07", "2029-09-06", "PRV001")
    assert not ok and "ya existe" in msg
    assert manager.contratos[0]["id"] == "CTR001"
    assert manager.contratos[0]["certificaciones"] == []


def test_certification_is_replaced_per_year(manager):
    manager.add_proveedor("ETAPA EP")
    manager.add_contrato("RE-1", "2026-09-07", "2029-09-06", "PRV001")

    manager.set_certificacion("CTR001", 2027, "CERT-A", "REG-A")
    manager.set_certificacion("CTR001", 2026, "CERT-0", "REG-0")
    manager.set_certificacion("CTR001", 2027, "CERT-B", "REG-B")   # reemplaza, no duplica

    certs = manager.contratos[0]["certificaciones"]
    assert [(c["anio"], c["certificacion"]) for c in certs] == [(2026, "CERT-0"), (2027, "CERT-B")]
    assert not manager.set_certificacion("CTR999", 2026, None, None)[0]


def test_location_name_is_unique_ignoring_case_accents_and_spaces(manager):
    assert manager.add_ubicacion("México y Américas", "radar")[0]
    ok, msg = manager.add_ubicacion("  MEXICO  Y   AMERICAS ", "radar")
    assert not ok and "UBI001" in msg
    assert len(manager.ubicaciones) == 1


def test_location_type_must_be_valid(manager):
    ok, msg = manager.add_ubicacion("Sitio", "bodega")
    assert not ok and "no válido" in msg
    assert manager.add_ubicacion("Sitio", "agencia")[0]


def test_catalogs_are_written_to_disk(manager):
    manager.add_proveedor("ETAPA EP")
    manager.add_ubicacion("Capulispamba", "agencia", gps="-2.9, -79.0")
    manager.save()

    saved = _saved(manager)
    assert saved["proveedores"][0]["razon_social"] == "ETAPA EP"
    assert saved["ubicaciones"][0]["gps"] == "-2.9, -79.0"
    assert ServicesManager(manager.ruta_servicios).ubicaciones[0]["id"] == "UBI001"


# ── Formularios ────────────────────────────────────────────────────────────

def test_provider_form_saves_clean_values(manager):
    messages = []
    form = ProveedorForm(manager, messages.append, lambda: None)
    form.razon_social.value = "  ETAPA   EP "
    form.ruc.value = "1234567890001"

    form._guardar(None)

    assert messages == ["Proveedor ETAPA EP agregado"]
    assert _saved(manager)["proveedores"][0]["razon_social"] == "ETAPA EP"
    assert form.razon_social.value == ""


def test_provider_form_rejects_missing_name_and_short_ruc(manager):
    form = ProveedorForm(manager, lambda m: None, lambda: None)
    form.ruc.value = "123"

    form._guardar(None)

    assert form.razon_social.error_text == "Obligatorio"
    assert form.ruc.error_text == "El RUC tiene 13 dígitos"
    assert manager.proveedores == []


def test_location_form_requires_type_and_name(manager):
    form = UbicacionForm(manager, lambda m: None, lambda: None)

    form._guardar(None)

    assert form.nombre.error_text == "Obligatorio"
    assert form.tipo.error_text == "Obligatorio"
    assert manager.ubicaciones == []


def test_location_form_saves_and_reports_duplicate(manager):
    messages = []
    form = UbicacionForm(manager, messages.append, lambda: None)
    form.nombre.value = "CAPULISPAMBA"
    form.tipo.value = "agencia"
    form.calle_principal.value = "PANAMERICANA NORTE"
    form._guardar(None)
    assert messages == ["Ubicación CAPULISPAMBA agregada"]

    form.nombre.value = "capulispamba"
    form.tipo.value = "agencia"
    form._guardar(None)

    assert form.status.visible and "ya existe" in form.status.value
    assert len(manager.ubicaciones) == 1


def test_contract_form_saves_with_provider_chosen_by_name(manager):
    manager.add_proveedor("ETAPA EP")
    manager.save()
    messages = []
    form = ContratoForm(manager, messages.append, lambda: None)
    form.codigo.value = "RE-CEP-EMOVEP-2026-03"
    form.proveedor.value = "ETAPA EP"
    form.monto.value = "1500.50"
    form.fecha_inicio.value = "2026-09-07"
    form.fecha_fin.value = "2029-09-06"
    form.plazo_dias.value = "1105"

    form._guardar(None)

    assert messages == ["Contrato RE-CEP-EMOVEP-2026-03 agregado"]
    saved = _saved(manager)["contratos"][0]
    assert saved["proveedor_id"] == "PRV001"
    assert saved["monto"] == 1500.5 and saved["plazo_dias"] == 1105


def test_contract_form_without_provider_or_with_inverted_dates(manager):
    form = ContratoForm(manager, lambda m: None, lambda: None)
    assert form.proveedor.helper_text            # avisa que falta registrar un proveedor
    form.codigo.value = "RE-1"
    form.fecha_inicio.value = "2029-09-06"
    form.fecha_fin.value = "2026-09-07"

    form._guardar(None)

    assert form.proveedor.error_text == "Obligatorio"
    assert form.fecha_fin.error_text == "La fecha fin es anterior a la de inicio"
    assert manager.contratos == []


# ── Validadores nuevos ─────────────────────────────────────────────────────

@pytest.mark.parametrize("text, expected", [
    ("re-cep emovep_2026-03", "RE-CEPEMOVEP2026-03"),
    ("", ""),
])
def test_normalize_process_code(text, expected):
    assert val.normalize_process_code(text) == expected


def test_ruc_format_and_validation():
    assert val.format_ruc_input("19-60000090001 99") == "1960000090001"
    assert val.validate_ruc("") is None
    assert val.validate_ruc("1960000090001") is None
    assert val.validate_ruc("12345") == "El RUC tiene 13 dígitos"


@pytest.mark.parametrize("text, expected", [
    ("499714,78", "499714.78"),
    ("12a.5.6", "12.56"),
    ("1.23456", "1.23"),
    ("abc", ""),
    ("10.", "10."),
])
def test_format_money_input(text, expected):
    assert val.format_money_input(text) == expected


def test_money_decimals_can_be_widened_and_validated():
    assert val.format_money_input("109.201234", max_decimals=4) == "109.2012"
    assert val.validate_money("109.2012") is None
    assert val.validate_money("") is None
    assert val.validate_money("10.") is not None
