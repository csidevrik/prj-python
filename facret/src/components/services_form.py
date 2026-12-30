"""
Formularios para agregar servicios (HOUSING, INTERNET, DATOS)
Componentes reutilizables para Contratos ETAPA

Validación: cada campo no deja escribir lo que no corresponde (fechas con guiones automáticos, solo
dígitos, etc.) y muestra su error debajo (reglas en `logic/validators.py`). Al guardar se revisa todo
junto y, si algo falla, el mensaje queda visible en el formulario.
"""

import flet as ft
from typing import Callable, Optional
from components.hud_select import HudOption, HudSelect
from components.panel import check_field, form_dropdown, form_field, text_button
from config.theme import AppTheme as T
from logic import validators as val
from logic.services_manager import ServicesManager


class ServiceFormContainer(ft.Container):
    """Contenedor base para formularios de servicios."""

    def __init__(self, manager: ServicesManager, on_save: Callable, on_close: Callable):
        super().__init__()
        self.manager = manager
        self.on_save = on_save
        self.on_close = on_close
        self.padding = 20
        self.border_radius = 10
        # Mensaje general de error (falta un obligatorio, falló el guardado…)
        self.status = ft.Text("", size=T.TEXT_SMALL, color=T.ERROR, visible=False)
        self._fields: list[ft.TextField] = []   # campos con validación (los registra _track)

    # ── Construcción de campos ─────────────────────────────────────────────

    def _track(self, field: ft.TextField) -> ft.TextField:
        """Registra el campo para revisarlo y limpiarlo junto con los demás."""
        self._fields.append(field)
        return field

    def _build_text_field(self, label: str, hint: str = "", required: bool = False,
                          multiline: bool = False, **kwargs) -> ft.TextField:
        """Campo de texto con el estilo de la app (components/panel.py)."""
        return self._track(form_field(label, hint, multiline=multiline, required=required, **kwargs))

    def _build_code_field(self, hint: str) -> ft.TextField:
        """Código de servicio: obligatorio, mayúsculas, solo letras y números."""
        return self._build_text_field("Código servicio", hint, required=True,
                                      formatter=val.normalize_code)

    def _build_date_field(self, label: str, required: bool = False) -> ft.TextField:
        """Fecha AAAA-MM-DD: solo se escriben números y los guiones se ponen solos."""
        return self._build_text_field(label, "AAAA-MM-DD", required=required,
                                      formatter=val.format_date_input, validator=val.validate_date)

    def _build_digits_field(self, label: str, hint: str = "", max_len: int = 6,
                            validator=None) -> ft.TextField:
        """Campo que solo acepta números."""
        return self._build_text_field(label, hint, formatter=lambda t: val.format_digits(t, max_len),
                                      validator=validator)

    def _build_bandwidth_field(self, hint: str) -> ft.TextField:
        return self._build_text_field("Bandwidth", hint, formatter=val.format_bandwidth_input,
                                      validator=val.validate_bandwidth)

    def _build_dropdown(self, label: str, options: list) -> ft.Dropdown:
        """Lista desplegable con el estilo de la app (components/panel.py)."""
        return form_dropdown(label, options)

    def _build_group_select(self) -> HudSelect:
        """Selector de grupos leído de la tabla `grupos`; al pasar por una opción muestra su ficha."""
        return HudSelect("Grupo", [
            HudOption(g["id"], g["nombre"], g["descripcion"], g["categoria"])
            for g in self.manager.get_groups()
        ])

    def _build_basic_rows(self) -> list[ft.Control]:
        """Filas de datos básicos compartidas: grupo (en su fila, porque su ficha se despliega al lado),
        y estado + fechas."""
        self.estado.expand = True
        self.fecha_inicio.expand = True
        self.fecha_fin.expand = True
        return [
            ft.Row([self.grupo]),
            ft.Row([self.estado, self.fecha_inicio, self.fecha_fin], spacing=10),
        ]

    def _build_button_row(self, guardar_callback: Callable) -> ft.Control:
        """Mensaje de error y botones Guardar/Cancelar (los mismos botones de la app, `text_button`)."""
        return ft.Column(
            [
                self.status,
                ft.Row(
                    [
                        text_button("save", "Guardar", guardar_callback),
                        text_button("close", "Cancelar", lambda e: self.on_close()),
                    ],
                    alignment=ft.MainAxisAlignment.END,
                    spacing=T.SPACE_S,
                ),
            ],
            spacing=T.SPACE_S,
        )

    # ── Validación y guardado ──────────────────────────────────────────────

    def _show_error(self, message: str):
        self.status.value = message
        self.status.visible = True
        if self.status.page:
            self.status.update()

    def _clear_status(self):
        self.status.visible = False
        if self.status.page:
            self.status.update()

    def _check_all(self) -> bool:
        """Revisa todos los campos, el grupo y las fechas entre sí; muestra los errores."""
        ok = all([check_field(f) for f in self._fields])   # lista: se revisan todos, no solo hasta el primero

        self.grupo.set_error(not self.grupo.value)
        ok = ok and bool(self.grupo.value)

        # Las fechas, entre sí y contra el período del contrato
        period = (self.manager.metadata.get("servicio_inicio", ""), self.manager.metadata.get("servicio_fin", ""))
        for field in (self.fecha_inicio, self.fecha_fin):
            if not field.error_text and field.value:   # Flet devuelve "" (no None) si no hay error
                field.error_text = val.validate_in_period(field.value, *period)
        if not self.fecha_fin.error_text:
            self.fecha_fin.error_text = val.validate_date_order(self.fecha_inicio.value or "", self.fecha_fin.value or "")
        for field in (self.fecha_inicio, self.fecha_fin):
            if field.error_text:
                ok = False
            if field.page:
                field.update()

        if not ok:
            self._show_error("Revisa los campos marcados: falta algo obligatorio o hay datos no válidos.")
        else:
            self._clear_status()
        return ok

    def _finish(self, ok: bool, message: str):
        """Cierra el guardado: si el gestor rechazó el servicio o no se pudo escribir el archivo, lo dice."""
        if not ok:
            self._show_error(message)
            return
        saved, save_message = self.manager.save()
        if not saved:
            self.manager.reload()   # descarta lo agregado en memoria, para poder reintentar
            self._show_error(save_message)
            return
        self._clear_fields()
        self._clear_status()
        self.on_save(message)

    def _clear_fields(self):
        """Limpia los campos después de guardar."""
        for field in self._fields:
            field.value = ""
            field.error_text = None
        self.grupo.value = None
        self.estado.value = None

    @staticmethod
    def _text(field: ft.TextField) -> str:
        """Lo escrito en el campo, sin espacios sobrantes."""
        return val.clean_text(field.value)

    def _optional(self, field: ft.TextField) -> Optional[str]:
        return self._text(field) or None


class HousingForm(ServiceFormContainer):
    """Formulario para servicios de HOUSING."""

    def __init__(self, manager: ServicesManager, on_save: Callable, on_close: Callable):
        super().__init__(manager, on_save, on_close)
        self.build_ui()

    def build_ui(self):
        """Construye la interfaz del formulario."""
        self.cod_serv = self._build_code_field("ej: HOU00013")
        self.grupo = self._build_group_select()
        self.estado = self._build_dropdown("Estado", ["activo", "inactivo", "suspendido"])
        self.fecha_inicio = self._build_date_field("Fecha inicio", required=True)
        self.fecha_fin = self._build_date_field("Fecha fin")

        self.ubicacion = self._build_text_field(
            "Ubicación del housing",
            "ej: TIO PULLO Y DEL CEBOLLAR, DATA CENTER ETAPA EP",
            multiline=True,
        )
        self.rack = self._build_text_field("Rack", "(opcional)")
        self.u_fisica = self._build_digits_field("U Física", "ej: 0", max_len=3)
        self.rack.expand = True
        self.u_fisica.expand = True
        self.notas = self._build_text_field(
            "Notas/Descripción", "Información adicional", multiline=True
        )

        self.content = ft.Column(
            [
                ft.Text("DATOS BÁSICOS", size=14, weight="bold"),
                self.cod_serv,
                *self._build_basic_rows(),
                ft.Divider(),
                ft.Text("UBICACIÓN DEL HOUSING", size=14, weight="bold"),
                self.ubicacion,
                ft.Row([self.rack, self.u_fisica], spacing=10),
                self.notas,
                ft.Divider(),
                self._build_button_row(self._guardar),
            ],
            spacing=10,
            scroll=ft.ScrollMode.AUTO,
        )

    def _guardar(self, e):
        """Valida y guarda el servicio."""
        if not self._check_all():
            return
        try:
            ok, msg = self.manager.add_housing(
                cod_serv=self._text(self.cod_serv),
                grupo=self.grupo.value,
                fecha_inicio=self.fecha_inicio.value,
                fecha_fin=self.fecha_fin.value or "",
                ubicacion=self._text(self.ubicacion),
                estado=self.estado.value or "activo",
                rack=self._optional(self.rack),
                u_fisica=int(self.u_fisica.value) if self.u_fisica.value else None,
                notas=self._optional(self.notas),
            )
        except Exception as ex:
            self._show_error(f"No se pudo guardar: {ex}")
            return
        self._finish(ok, msg)


class InternetForm(ServiceFormContainer):
    """Formulario para servicios de INTERNET: una sola ubicación (agencia), no dos extremos."""

    def __init__(self, manager: ServicesManager, on_save: Callable, on_close: Callable):
        super().__init__(manager, on_save, on_close)
        self.build_ui()

    def build_ui(self):
        """Construye la interfaz del formulario."""
        self.cod_serv = self._build_code_field("ej: I0247963")
        self.grupo = self._build_group_select()
        self.estado = self._build_dropdown("Estado", ["activo", "inactivo", "suspendido"])
        self.fecha_inicio = self._build_date_field("Fecha inicio", required=True)
        self.fecha_fin = self._build_date_field("Fecha fin")

        self.bandwidth = self._build_bandwidth_field("ej: 25 MBPS")
        self.sdwan = ft.Checkbox(label="SDWAN activo", value=False)

        # Ubicación (una sola)
        self.agencia = self._build_text_field("Agencia", "ej: CAPULISPAMBA", required=True)
        self.ubicacion = self._build_text_field(
            "Ubicación/Dirección", "ej: Calle X, Sector Y (puede quedar por revisar)"
        )
        self.ip_publica = self._build_text_field(
            "IP pública", "(opcional) ej: 190.15.20.30",
            formatter=val.format_ip_input, validator=val.validate_ip,
        )
        self.gps = self._build_text_field(
            "Coordenadas GPS", "(opcional) ej: -2.9001, -79.0059",
            formatter=val.format_gps_input, validator=val.validate_gps,
        )

        self.notas = self._build_text_field(
            "Notas/Observaciones",
            "ej: Revisar dirección, falta IP pública",
            multiline=True,
        )

        self.content = ft.Column(
            [
                ft.Text("DATOS BÁSICOS", size=14, weight="bold"),
                self.cod_serv,
                *self._build_basic_rows(),
                ft.Divider(),
                ft.Text("CARACTERÍSTICA DEL SERVICIO", size=14, weight="bold"),
                self.bandwidth,
                self.sdwan,
                ft.Divider(),
                ft.Text("UBICACIÓN", size=14, weight="bold"),
                self.agencia,
                self.ubicacion,
                self.ip_publica,
                self.gps,
                ft.Divider(),
                ft.Text("NOTAS/OBSERVACIONES", size=14, weight="bold"),
                self.notas,
                ft.Divider(),
                self._build_button_row(self._guardar),
            ],
            spacing=10,
            scroll=ft.ScrollMode.AUTO,
        )

    def _guardar(self, e):
        """Valida y guarda el servicio."""
        if not self._check_all():
            return
        try:
            ok, msg = self.manager.add_internet(
                cod_serv=self._text(self.cod_serv),
                grupo=self.grupo.value,
                fecha_inicio=self.fecha_inicio.value,
                fecha_fin=self.fecha_fin.value or "",
                bandwidth=self._text(self.bandwidth) or "—",
                agencia=self._text(self.agencia),
                ubicacion=self._text(self.ubicacion),
                ip_publica=self._optional(self.ip_publica),
                gps=self._optional(self.gps),
                estado=self.estado.value or "activo",
                sdwan=self.sdwan.value,
                notas=self._optional(self.notas),
            )
        except Exception as ex:
            self._show_error(f"No se pudo guardar: {ex}")
            return
        self._finish(ok, msg)

    def _clear_fields(self):
        super()._clear_fields()
        self.sdwan.value = False


class DatosForm(ServiceFormContainer):
    """Formulario para servicios de DATOS (SIN IP pública, solo ubicaciones)."""

    def __init__(self, manager: ServicesManager, on_save: Callable, on_close: Callable):
        super().__init__(manager, on_save, on_close)
        self.build_ui()

    def build_ui(self):
        """Construye la interfaz del formulario."""
        self.cod_serv = self._build_code_field("ej: RDD02300")
        self.grupo = self._build_group_select()
        self.estado = self._build_dropdown("Estado", ["activo", "inactivo", "suspendido"])
        self.fecha_inicio = self._build_date_field("Fecha inicio", required=True)
        self.fecha_fin = self._build_date_field("Fecha fin")

        self.bandwidth = self._build_bandwidth_field("ej: 50 MBPS")
        self.tipo_enlace = self._build_dropdown(
            "Tipo de enlace", ["Punto a punto", "Multipunto", "MPLS"]
        )

        # Extremo A (SIN IP)
        self.extremo_a_ubicacion = self._build_text_field(
            "Extremo A - Ubicación/Dirección", "REVISAR DIRECCIÓN", required=True
        )
        self.extremo_a_vlan = self._build_digits_field(
            "Extremo A - VLAN", "(opcional) 1 a 4094", max_len=4, validator=val.validate_vlan
        )

        # Extremo B (SIN IP)
        self.extremo_b_ubicacion = self._build_text_field(
            "Extremo B - Ubicación/Dirección", "REVISAR DIRECCIÓN"
        )
        self.extremo_b_vlan = self._build_digits_field(
            "Extremo B - VLAN", "(opcional) 1 a 4094", max_len=4, validator=val.validate_vlan
        )

        self.isp = self._build_text_field("ISP/Proveedor", "ej: ETAPA")

        self.notas = self._build_text_field(
            "Notas/Observaciones",
            "ej: Direcciones incompletas, falta revisar con compras públicas",
            multiline=True,
        )

        self.content = ft.Column(
            [
                ft.Text("DATOS BÁSICOS", size=14, weight="bold"),
                self.cod_serv,
                *self._build_basic_rows(),
                ft.Divider(),
                ft.Text("CARACTERÍSTICA DEL SERVICIO", size=14, weight="bold"),
                self.bandwidth,
                self.tipo_enlace,
                ft.Divider(),
                ft.Text("EXTREMO A (Origen)", size=14, weight="bold", color=T.ERROR),
                self.extremo_a_ubicacion,
                self.extremo_a_vlan,
                ft.Divider(),
                ft.Text("EXTREMO B (Destino)", size=14, weight="bold", color=T.ERROR),
                self.extremo_b_ubicacion,
                self.extremo_b_vlan,
                ft.Divider(),
                self.isp,
                ft.Divider(),
                ft.Text("NOTAS/OBSERVACIONES", size=14, weight="bold"),
                self.notas,
                ft.Divider(),
                self._build_button_row(self._guardar),
            ],
            spacing=10,
            scroll=ft.ScrollMode.AUTO,
        )

    def _guardar(self, e):
        """Valida y guarda el servicio."""
        if not self._check_all():
            return
        try:
            ok, msg = self.manager.add_datos(
                cod_serv=self._text(self.cod_serv),
                grupo=self.grupo.value,
                fecha_inicio=self.fecha_inicio.value,
                fecha_fin=self.fecha_fin.value or "",
                bandwidth=self._text(self.bandwidth) or "—",
                extremo_a_ubicacion=self._text(self.extremo_a_ubicacion),
                extremo_b_ubicacion=self._text(self.extremo_b_ubicacion),
                estado=self.estado.value or "activo",
                tipo_enlace=self.tipo_enlace.value or "Punto a punto",
                extremo_a_vlan=self._optional(self.extremo_a_vlan),
                extremo_b_vlan=self._optional(self.extremo_b_vlan),
                isp=self._text(self.isp) or "ETAPA",
                notas=self._optional(self.notas),
            )
        except Exception as ex:
            self._show_error(f"No se pudo guardar: {ex}")
            return
        self._finish(ok, msg)

    def _clear_fields(self):
        super()._clear_fields()
        self.tipo_enlace.value = None
