import json
from models.models import (
    Agencia, Evento, Upgrade,
    EnlaceInternet, EnlaceDatos, EnlaceHousing,
    GrupoServicios, Contrato,
)
from logic.app_paths import seed_from_project

# Datos en %APPDATA%\FACRET\data (ver logic/app_paths.py). La primera vez se copian los
# que había dentro del proyecto (facret/data/); si no hay ninguno, la lista queda vacía.


def load_agencias() -> dict[str, Agencia]:
    """Carga el catálogo maestro de agencias ({} si todavía no hay catálogo)."""
    path = seed_from_project("agencias.json")
    if not path.exists():
        return {}
    with open(path, encoding="utf-8") as f:
        raw = json.load(f)
    return {k: Agencia(**v) for k, v in raw.items()}


def _parse_eventos(raw: list[dict]) -> list[Evento]:
    return [Evento(**e) for e in raw]


def _parse_upgrade(raw: dict | None) -> Upgrade | None:
    if not raw:
        return None
    return Upgrade(**raw)


def _parse_servicio(
    raw: dict,
    agencias: dict[str, Agencia],
) -> EnlaceInternet | EnlaceDatos | EnlaceHousing:
    tipo = raw["tipo"]
    eventos = _parse_eventos(raw.get("eventos", []))
    upgrade = _parse_upgrade(raw.get("upgrade"))

    if tipo == "internet":
        agencia_id = raw["agencia_id"]
        return EnlaceInternet(
            cod_serv=raw.get("cod_serv"),
            agencia_id=agencia_id,
            grupo=raw["grupo"],
            isp=raw["isp"],
            sdwan=raw["sdwan"],
            tecnologia=raw.get("tecnologia", ""),
            bandwidth=raw["bandwidth"],
            valor_mensual=raw["valor_mensual"],
            ip_publica=raw.get("ip_publica", ""),
            estado=raw["estado"],
            estado_operativo=raw["estado_operativo"],
            dias_servicio=raw["dias_servicio"],
            vigencia_meses=raw.get("vigencia_meses"),
            fecha_inicio=raw.get("fecha_inicio"),
            fecha_fin=raw.get("fecha_fin"),
            fecha_fin_real=raw.get("fecha_fin_real"),
            notas=raw.get("notas", ""),
            upgrade=upgrade,
            eventos=eventos,
            agencia=agencias.get(agencia_id),
        )

    if tipo == "datos":
        extremo_a = raw["extremo_a"]
        extremo_b = raw["extremo_b"]
        return EnlaceDatos(
            cod_serv=raw.get("cod_serv"),
            extremo_a=extremo_a,
            extremo_b=extremo_b,
            grupo=raw["grupo"],
            isp=raw["isp"],
            sdwan=raw["sdwan"],
            tecnologia=raw.get("tecnologia", ""),
            bandwidth=raw["bandwidth"],
            valor_mensual=raw["valor_mensual"],
            ip_publica=raw.get("ip_publica", ""),
            estado=raw["estado"],
            estado_operativo=raw["estado_operativo"],
            dias_servicio=raw["dias_servicio"],
            vigencia_meses=raw.get("vigencia_meses"),
            fecha_inicio=raw.get("fecha_inicio"),
            fecha_fin=raw.get("fecha_fin"),
            fecha_fin_real=raw.get("fecha_fin_real"),
            notas=raw.get("notas", ""),
            upgrade=upgrade,
            eventos=eventos,
            agencia_extremo_a=agencias.get(extremo_a),
            agencia_extremo_b=agencias.get(extremo_b),
        )

    if tipo == "housing":
        agencia_id = raw["agencia_id"]
        return EnlaceHousing(
            cod_serv=raw.get("cod_serv"),
            agencia_id=agencia_id,
            grupo=raw["grupo"],
            estado=raw["estado"],
            valor_mensual=raw.get("valor_mensual", 0.0),
            fecha_inicio=raw.get("fecha_inicio"),
            fecha_fin=raw.get("fecha_fin"),
            fecha_fin_real=raw.get("fecha_fin_real"),
            notas=raw.get("notas", ""),
            upgrade=upgrade,
            eventos=eventos,
            agencia=agencias.get(agencia_id),
        )

    raise ValueError(f"Tipo de servicio desconocido: '{tipo}' en {raw.get('cod_serv')}")


def _parse_contrato(raw: dict, agencias: dict[str, Agencia]) -> Contrato:
    grupos = [
        GrupoServicios(
            id=g["id"],
            nombre=g["nombre"],
            servicios=[_parse_servicio(s, agencias) for s in g["servicios"]],
        )
        for g in raw.get("grupos", [])
    ]
    return Contrato(
        id=raw["id"],
        nombre=raw["nombre"],
        proveedor=raw["proveedor"],
        administrador=raw["administrador"],
        fecha_inicio=raw["fecha_inicio"],
        fecha_fin=raw["fecha_fin"],
        duracion_meses=raw["duracion_meses"],
        estado=raw["estado"],
        grupos=grupos,
    )


def load_contratos() -> list[Contrato]:
    """Carga todos los contratos de data/contracts/*.json con agencias resueltas."""
    agencias = load_agencias()
    contratos = []
    for path in sorted(seed_from_project("contracts").glob("*.json")):
        with open(path, encoding="utf-8") as f:
            raw = json.load(f)
        contratos.append(_parse_contrato(raw, agencias))
    return contratos


def load_servicios_flat() -> list[EnlaceInternet | EnlaceDatos | EnlaceHousing]:
    """Retorna todos los servicios de todos los contratos en una lista plana."""
    return [s for c in load_contratos() for s in c.servicios_flat()]
