"""
Formularios para agregar servicios (HOUSING, INTERNET, DATOS)
Componentes reutilizables para Contratos ETAPA
"""

import flet as ft
from typing import Callable, Optional
from components.hud_select import HudOption, HudSelect
from components.panel import form_dropdown, form_field, text_button
from config.theme import AppTheme as T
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

    def _build_text_field(
        self, label: str, hint: str = "", required: bool = False, multiline: bool = False
    ) -> ft.TextField:
        """Campo de texto con el estilo de la app (components/panel.py)."""
        return form_field(label, hint, multiline=multiline)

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

    def _build_date_field(self, label: str) -> ft.TextField:
        """Campo de fecha (formato YYYY-MM-DD)."""
        return form_field(label, "YYYY-MM-DD")

    def _build_button_row(self, guardar_callback: Callable):
        """Fila de botones Guardar/Cancelar, los mismos botones de la app (`text_button`)."""
        return ft.Row(
            [
                text_button("save", "Guardar", guardar_callback),
                text_button("close", "Cancelar", lambda e: self.on_close()),
            ],
            alignment=ft.MainAxisAlignment.END,
            spacing=T.SPACE_S,
        )


class HousingForm(ServiceFormContainer):
    """Formulario para servicios de HOUSING."""

    def __init__(self, manager: ServicesManager, on_save: Callable, on_close: Callable):
        super().__init__(manager, on_save, on_close)
        self.build_ui()

    def build_ui(self):
        """Construye la interfaz del formulario."""
        # Campos
        self.cod_serv = self._build_text_field("Código servicio", "ej: HOU00013")
        self.grupo = self._build_group_select()
        self.estado = self._build_dropdown("Estado", ["activo", "inactivo", "suspendido"])
        self.fecha_inicio = self._build_date_field("Fecha inicio")
        self.fecha_fin = self._build_date_field("Fecha fin")

        self.ubicacion = self._build_text_field(
            "Ubicación del housing",
            "ej: TIO PULLO Y DEL CEBOLLAR, DATA CENTER ETAPA EP",
            multiline=True,
        )
        self.rack = self._build_text_field("Rack", "(opcional)")
        self.u_fisica = self._build_text_field("U Física", "ej: 0")
        self.notas = self._build_text_field(
            "Notas/Descripción", "Información adicional", multiline=True
        )

        # Contenido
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
        # Validación básica
        if not self.cod_serv.value or not self.grupo.value or not self.fecha_inicio.value:
            ft.snack_bar = ft.SnackBar(ft.Text("Llena los campos obligatorios"))
            return

        exito, msg = self.manager.add_housing(
            cod_serv=self.cod_serv.value,
            grupo=self.grupo.value,
            fecha_inicio=self.fecha_inicio.value,
            fecha_fin=self.fecha_fin.value,
            ubicacion=self.ubicacion.value,
            estado=self.estado.value or "activo",
            rack=self.rack.value or None,
            u_fisica=int(self.u_fisica.value) if self.u_fisica.value else None,
            notas=self.notas.value or None,
        )

        if exito:
            self.manager.save()
            self._limpiar_campos()
            self.on_save(msg)
        else:
            ft.snack_bar = ft.SnackBar(ft.Text(msg))

    def _limpiar_campos(self):
        """Limpia los campos después de guardar."""
        self.cod_serv.value = ""
        self.grupo.value = None
        self.estado.value = None
        self.fecha_inicio.value = ""
        self.fecha_fin.value = ""
        self.ubicacion.value = ""
        self.rack.value = ""
        self.u_fisica.value = ""
        self.notas.value = ""


class InternetForm(ServiceFormContainer):
    """Formulario para servicios de INTERNET: una sola ubicación (agencia), no dos extremos."""

    def __init__(self, manager: ServicesManager, on_save: Callable, on_close: Callable):
        super().__init__(manager, on_save, on_close)
        self.build_ui()

    def build_ui(self):
        """Construye la interfaz del formulario."""
        # Datos básicos
        self.cod_serv = self._build_text_field("Código servicio", "ej: I0247963")
        self.grupo = self._build_group_select()
        self.estado = self._build_dropdown("Estado", ["activo", "inactivo", "suspendido"])
        self.fecha_inicio = self._build_date_field("Fecha inicio")
        self.fecha_fin = self._build_date_field("Fecha fin")

        # Características
        self.bandwidth = self._build_text_field("Bandwidth", "ej: 25 MBPS")
        self.sdwan = ft.Checkbox(label="SDWAN activo", value=False)

        # Ubicación (una sola)
        self.agencia = self._build_text_field("Agencia", "ej: CAPULISPAMBA")
        self.ubicacion = self._build_text_field(
            "Ubicación/Dirección", "ej: Calle X, Sector Y (puede quedar por revisar)"
        )
        self.ip_publica = self._build_text_field("IP pública", "(opcional)")
        self.gps = self._build_text_field("Coordenadas GPS", "(opcional)")

        # Notas
        self.notas = self._build_text_field(
            "Notas/Observaciones",
            "ej: Revisar dirección, falta IP pública",
            multiline=True,
        )

        # Contenido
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
        if (
            not self.cod_serv.value
            or not self.grupo.value
            or not self.fecha_inicio.value
            or not self.agencia.value
        ):
            # Mostrar error
            return

        exito, msg = self.manager.add_internet(
            cod_serv=self.cod_serv.value,
            grupo=self.grupo.value,
            fecha_inicio=self.fecha_inicio.value,
            fecha_fin=self.fecha_fin.value,
            bandwidth=self.bandwidth.value or "—",
            agencia=self.agencia.value,
            ubicacion=self.ubicacion.value or "",
            ip_publica=self.ip_publica.value or None,
            gps=self.gps.value or None,
            estado=self.estado.value or "activo",
            sdwan=self.sdwan.value,
            notas=self.notas.value or None,
        )

        if exito:
            self.manager.save()
            self._limpiar_campos()
            self.on_save(msg)

    def _limpiar_campos(self):
        """Limpia los campos después de guardar."""
        self.cod_serv.value = ""
        self.grupo.value = None
        self.estado.value = None
        self.fecha_inicio.value = ""
        self.fecha_fin.value = ""
        self.bandwidth.value = ""
        self.sdwan.value = False
        self.agencia.value = ""
        self.ubicacion.value = ""
        self.ip_publica.value = ""
        self.gps.value = ""
        self.notas.value = ""


class DatosForm(ServiceFormContainer):
    """Formulario para servicios de DATOS (SIN IP pública, solo ubicaciones)."""

    def __init__(self, manager: ServicesManager, on_save: Callable, on_close: Callable):
        super().__init__(manager, on_save, on_close)
        self.build_ui()

    def build_ui(self):
        """Construye la interfaz del formulario."""
        # Datos básicos
        self.cod_serv = self._build_text_field("Código servicio", "ej: RDD02300")
        self.grupo = self._build_group_select()
        self.estado = self._build_dropdown("Estado", ["activo", "inactivo", "suspendido"])
        self.fecha_inicio = self._build_date_field("Fecha inicio")
        self.fecha_fin = self._build_date_field("Fecha fin")

        # Características
        self.bandwidth = self._build_text_field("Bandwidth", "ej: 50 MBPS")
        self.tipo_enlace = self._build_dropdown(
            "Tipo de enlace", ["Punto a punto", "Multipunto", "MPLS"]
        )

        # Extremo A (SIN IP)
        self.extremo_a_ubicacion = self._build_text_field(
            "Extremo A - Ubicación/Dirección", "⚠️ REVISAR DIRECCIÓN"
        )
        self.extremo_a_vlan = self._build_text_field("Extremo A - VLAN", "(vacío/pendiente)")

        # Extremo B (SIN IP)
        self.extremo_b_ubicacion = self._build_text_field(
            "Extremo B - Ubicación/Dirección", "⚠️ REVISAR DIRECCIÓN"
        )
        self.extremo_b_vlan = self._build_text_field("Extremo B - VLAN", "(vacío/pendiente)")

        # ISP
        self.isp = self._build_text_field("ISP/Proveedor", "ej: ETAPA")

        # Notas
        self.notas = self._build_text_field(
            "Notas/Observaciones",
            "ej: Direcciones incompletas, falta revisar con compras públicas",
            multiline=True,
        )

        # Contenido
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
        if (
            not self.cod_serv.value
            or not self.grupo.value
            or not self.fecha_inicio.value
            or not self.extremo_a_ubicacion.value
        ):
            return

        exito, msg = self.manager.add_datos(
            cod_serv=self.cod_serv.value,
            grupo=self.grupo.value,
            fecha_inicio=self.fecha_inicio.value,
            fecha_fin=self.fecha_fin.value,
            bandwidth=self.bandwidth.value or "—",
            extremo_a_ubicacion=self.extremo_a_ubicacion.value,
            extremo_b_ubicacion=self.extremo_b_ubicacion.value,
            estado=self.estado.value or "activo",
            tipo_enlace=self.tipo_enlace.value or "Punto a punto",
            extremo_a_vlan=self.extremo_a_vlan.value or None,
            extremo_b_vlan=self.extremo_b_vlan.value or None,
            isp=self.isp.value or "ETAPA",
            notas=self.notas.value or None,
        )

        if exito:
            self.manager.save()
            self._limpiar_campos()
            self.on_save(msg)

    def _limpiar_campos(self):
        """Limpia los campos después de guardar."""
        self.cod_serv.value = ""
        self.grupo.value = None
        self.estado.value = None
        self.fecha_inicio.value = ""
        self.fecha_fin.value = ""
        self.bandwidth.value = ""
        self.extremo_a_ubicacion.value = ""
        self.extremo_a_vlan.value = ""
        self.extremo_b_ubicacion.value = ""
        self.extremo_b_vlan.value = ""
        self.isp.value = ""
        self.notas.value = ""
