"""
Formularios de los catálogos del contrato: proveedores, contratos y ubicaciones.

Se abren desde Contratos ETAPA → Administrador de Servicios y guardan en `servicios.json`
(ver `logic/services_manager.py`). Comparten la base y la validación de `components/form_base.py`.
"""

import flet as ft
from typing import Callable
from components.form_base import FormContainer
from logic import validators as val
from logic.services_manager import UBICACION_TIPOS, ServicesManager


def _section(title: str) -> ft.Text:
    return ft.Text(title, size=14, weight="bold")


class ProveedorForm(FormContainer):
    """Datos del proveedor (contratista). Se piensa con los datos que pedirán los reportes de contratación pública."""

    def __init__(self, manager: ServicesManager, on_save: Callable, on_close: Callable):
        super().__init__(manager, on_save, on_close)
        self.razon_social = self._build_text_field("Razón social", "ej: ETAPA EP", required=True)
        self.ruc = self._build_text_field("RUC", "(13 dígitos)", formatter=val.format_ruc_input,
                                          validator=val.validate_ruc)
        self.direccion = self._build_text_field("Dirección", "(opcional)", multiline=True)
        self.nombre_sercop = self._build_text_field("Nombre ante el SERCOP", "(opcional)")
        self.contacto = self._build_text_field("Contacto", "(opcional) nombre, teléfono o correo")

        self.content = ft.Column(
            [
                _section("DATOS DEL PROVEEDOR"),
                self.razon_social,
                self.ruc,
                self.direccion,
                self.nombre_sercop,
                self.contacto,
                ft.Divider(),
                self._build_button_row(self._guardar),
            ],
            spacing=10,
            scroll=ft.ScrollMode.AUTO,
        )

    def _guardar(self, e):
        if not self._report(self._check_fields()):
            return
        try:
            ok, msg = self.manager.add_proveedor(
                razon_social=self._text(self.razon_social),
                ruc=self._optional(self.ruc),
                direccion=self._optional(self.direccion),
                nombre_sercop=self._optional(self.nombre_sercop),
                contacto=self._optional(self.contacto),
            )
        except Exception as ex:
            self._show_error(f"No se pudo guardar: {ex}")
            return
        self._finish(ok, msg)


class UbicacionForm(FormContainer):
    """Un sitio (agencia, radar, parada, centro de datos…). Los servicios se enlazan a una ubicación."""

    def __init__(self, manager: ServicesManager, on_save: Callable, on_close: Callable):
        super().__init__(manager, on_save, on_close)
        self.nombre = self._build_text_field("Nombre", "ej: CAPULISPAMBA", required=True)
        self.tipo = self._build_dropdown("Tipo de ubicación", list(UBICACION_TIPOS))
        self.calle_principal = self._build_text_field("Calle principal", "(opcional)")
        self.calle_secundaria = self._build_text_field("Calle secundaria", "(opcional)")
        self.gps = self._build_text_field(
            "Coordenadas GPS", "(opcional) ej: -2.9001, -79.0059",
            formatter=val.format_gps_input, validator=val.validate_gps,
        )
        self.notas = self._build_text_field("Notas", "(opcional)", multiline=True)

        self.content = ft.Column(
            [
                _section("UBICACIÓN"),
                self.nombre,
                self.tipo,
                self.calle_principal,
                self.calle_secundaria,
                self.gps,
                self.notas,
                ft.Divider(),
                self._build_button_row(self._guardar),
            ],
            spacing=10,
            scroll=ft.ScrollMode.AUTO,
        )

    def _guardar(self, e):
        ok = self._check_fields()
        ok = self._check_required_dropdown(self.tipo) and ok
        if not self._report(ok):
            return
        try:
            ok, msg = self.manager.add_ubicacion(
                nombre=self._text(self.nombre),
                tipo=self.tipo.value,
                calle_principal=self._optional(self.calle_principal),
                calle_secundaria=self._optional(self.calle_secundaria),
                gps=self._optional(self.gps),
                notas=self._optional(self.notas),
            )
        except Exception as ex:
            self._show_error(f"No se pudo guardar: {ex}")
            return
        self._finish(ok, msg)

    def _clear_fields(self):
        super()._clear_fields()
        self.tipo.value = None


class ContratoForm(FormContainer):
    """Datos del contrato. La fecha fin es la que terminan todos sus servicios."""

    def __init__(self, manager: ServicesManager, on_save: Callable, on_close: Callable):
        super().__init__(manager, on_save, on_close)
        self.codigo = self._build_text_field(
            "Código del proceso", "ej: RE-CEP-EMOVEP-2026-03", required=True,
            formatter=val.normalize_process_code,
        )
        self.nut = self._build_text_field("NUT", "(opcional)")
        self.objeto = self._build_text_field("Objeto", "(opcional)", multiline=True)
        # Proveedor: se elige de los ya registrados (nombre → id)
        self._proveedores = {p["razon_social"]: p["id"] for p in manager.get_proveedores()}
        self.proveedor = self._build_dropdown("Proveedor", list(self._proveedores))
        if not self._proveedores:
            self.proveedor.helper_text = "Aún no hay proveedores: registra primero uno"
        self.monto = self._build_text_field("Monto del contrato", "(opcional) ej: 499714.78",
                                            formatter=val.format_money_input, validator=val.validate_money)
        self.fecha_suscripcion = self._build_date_field("Fecha de suscripción")
        self.fecha_inicio = self._build_date_field("Inicio del servicio", required=True)
        self.fecha_fin = self._build_date_field("Fin del servicio", required=True)
        self.plazo_dias = self._build_digits_field("Plazo (días)", "(opcional) incluye instalación", max_len=5)
        self.partida = self._build_text_field("Partida presupuestaria", "(opcional)")
        for field in (self.fecha_suscripcion, self.fecha_inicio, self.fecha_fin):
            field.expand = True

        self.content = ft.Column(
            [
                _section("CONTRATO"),
                self.codigo,
                self.nut,
                self.objeto,
                self.proveedor,
                self.monto,
                ft.Divider(),
                _section("FECHAS"),
                ft.Row([self.fecha_suscripcion, self.fecha_inicio, self.fecha_fin], spacing=10),
                self.plazo_dias,
                ft.Divider(),
                self.partida,
                ft.Divider(),
                self._build_button_row(self._guardar),
            ],
            spacing=10,
            scroll=ft.ScrollMode.AUTO,
        )

    def _guardar(self, e):
        ok = self._check_fields()
        ok = self._check_required_dropdown(self.proveedor) and ok
        if not self.fecha_fin.error_text:
            self.fecha_fin.error_text = val.validate_date_order(self.fecha_inicio.value or "", self.fecha_fin.value or "")
            if self.fecha_fin.error_text:
                ok = False
            if self.fecha_fin.page:
                self.fecha_fin.update()
        if not self._report(ok):
            return
        try:
            ok, msg = self.manager.add_contrato(
                codigo=self._text(self.codigo),
                fecha_inicio=self.fecha_inicio.value,
                fecha_fin=self.fecha_fin.value,
                proveedor_id=self._proveedores[self.proveedor.value],
                objeto=self._optional(self.objeto),
                nut=self._optional(self.nut),
                monto=float(self.monto.value) if self.monto.value else None,
                fecha_suscripcion=self.fecha_suscripcion.value or None,
                plazo_dias=int(self.plazo_dias.value) if self.plazo_dias.value else None,
                partida=self._optional(self.partida),
            )
        except Exception as ex:
            self._show_error(f"No se pudo guardar: {ex}")
            return
        self._finish(ok, msg)

    def _clear_fields(self):
        super()._clear_fields()
        self.proveedor.value = None
