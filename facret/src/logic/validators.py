"""
Validadores y formateadores de los campos de los formularios de servicios.

Sin Flet: funciones puras que se pueden probar solas. Hay dos tipos:
  - `format_*` / `normalize_*`: reciben lo escrito y devuelven lo que debe quedar en el campo
    (por ejemplo, ponen los guiones de la fecha). Nunca fallan.
  - `validate_*`: devuelven un mensaje de error en español, o None si el valor está bien.
    Un campo vacío siempre es válido aquí: lo obligatorio lo decide el formulario.
"""

import ipaddress
import re
from datetime import date
from typing import Optional

BANDWIDTH_UNITS = ("KBPS", "MBPS", "GBPS")


# ── Texto ──────────────────────────────────────────────────────────────────

def clean_text(text: Optional[str]) -> str:
    """Quita espacios de los extremos y junta los espacios repetidos."""
    return re.sub(r"\s+", " ", text or "").strip()


def normalize_code(text: str) -> str:
    """Código de servicio: mayúsculas, solo letras y números."""
    return re.sub(r"[^A-Za-z0-9]", "", text or "").upper()


def format_digits(text: str, max_len: int = 6) -> str:
    """Solo dígitos, hasta `max_len`."""
    return re.sub(r"\D", "", text or "")[:max_len]


def normalize_process_code(text: str) -> str:
    """Código de proceso del contrato (ej: RE-CEP-EMOVEP-2026-03): mayúsculas, letras, números y guiones."""
    return re.sub(r"[^A-Za-z0-9\-]", "", text or "").upper()


def format_ruc_input(text: str) -> str:
    """El RUC ecuatoriano tiene 13 dígitos."""
    return format_digits(text, 13)


def validate_ruc(text: str) -> Optional[str]:
    if not text:
        return None
    if not re.fullmatch(r"\d{13}", text):
        return "El RUC tiene 13 dígitos"
    return None


def format_money_input(text: str, max_decimals: int = 2) -> str:
    """Un valor en dólares: dígitos y un solo punto decimal (la coma se toma como punto)."""
    cleaned = re.sub(r"[^0-9.,]", "", text or "").replace(",", ".")
    whole, dot, fraction = cleaned.partition(".")
    fraction = fraction.replace(".", "")[:max_decimals]
    return whole + (dot + fraction if dot else "")


def validate_money(text: str) -> Optional[str]:
    if not text:
        return None
    if not re.fullmatch(r"\d+(?:\.\d+)?", text):
        return "Valor con punto decimal, ej: 1500.50"
    return None


# ── Fechas ─────────────────────────────────────────────────────────────────

def format_date_input(text: str) -> str:
    """Escribes 20260907 y queda 2026-09-07: deja solo dígitos y pone los guiones."""
    digits = re.sub(r"\D", "", text or "")[:8]
    out = digits[:4]
    if len(digits) > 4:
        out += "-" + digits[4:6]
    if len(digits) > 6:
        out += "-" + digits[6:8]
    return out


def parse_date(text: str) -> Optional[date]:
    """La fecha AAAA-MM-DD como `date`, o None si no es una fecha real."""
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", text or ""):
        return None
    try:
        return date.fromisoformat(text)
    except ValueError:
        return None


def validate_date(text: str) -> Optional[str]:
    if not text:
        return None
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", text):
        return "Fecha incompleta (AAAA-MM-DD)"
    if parse_date(text) is None:
        return "No es una fecha real"
    return None


def validate_date_order(start: str, end: str) -> Optional[str]:
    """Error si la fecha fin es anterior a la de inicio (solo si las dos son fechas reales)."""
    d_start, d_end = parse_date(start), parse_date(end)
    if d_start and d_end and d_end < d_start:
        return "La fecha fin es anterior a la de inicio"
    return None


def validate_in_period(text: str, period_start: str, period_end: str) -> Optional[str]:
    """Error si la fecha cae fuera del período del contrato (solo si es una fecha real)."""
    d, d_start, d_end = parse_date(text), parse_date(period_start), parse_date(period_end)
    if d and d_start and d_end and not d_start <= d <= d_end:
        return f"Fuera del contrato ({period_start} a {period_end})"
    return None


# ── Red ────────────────────────────────────────────────────────────────────

def format_ip_input(text: str) -> str:
    return re.sub(r"[^0-9.]", "", text or "")


def validate_ip(text: str) -> Optional[str]:
    if not text:
        return None
    try:
        ipaddress.IPv4Address(text)
    except ValueError:
        return "IP no válida (ej: 190.15.20.30)"
    return None


def validate_vlan(text: str) -> Optional[str]:
    if not text:
        return None
    if not text.isdigit() or not 1 <= int(text) <= 4094:
        return "VLAN entre 1 y 4094"
    return None


def format_gps_input(text: str) -> str:
    return re.sub(r"[^0-9.,\- ]", "", text or "")


def validate_gps(text: str) -> Optional[str]:
    """Latitud y longitud separadas por coma, ej: -2.9001, -79.0059."""
    if not text:
        return None
    parts = [p.strip() for p in text.split(",")]
    try:
        lat, lon = (float(p) for p in parts) if len(parts) == 2 else (None, None)
    except ValueError:
        lat = lon = None
    if lat is None or not (-90 <= lat <= 90 and -180 <= lon <= 180):
        return "Use latitud, longitud (ej: -2.9001, -79.0059)"
    return None


def format_bandwidth_input(text: str) -> str:
    return re.sub(r"[^0-9.,A-Za-z ]", "", text or "").upper()


def validate_bandwidth(text: str) -> Optional[str]:
    if not text:
        return None
    if not re.fullmatch(rf"\d+(?:[.,]\d+)?\s?({'|'.join(BANDWIDTH_UNITS)})", text.upper()):
        return "Número y unidad, ej: 25 MBPS"
    return None
