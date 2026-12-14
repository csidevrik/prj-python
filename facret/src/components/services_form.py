"""
Formularios para agregar servicios (HOUSING, INTERNET, DATOS)
Componentes reutilizables para Contratos ETAPA
"""

import flet as ft
from typing import Callable, Optional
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

    def _build_header(self, titulo: str) -> ft.Row:
        """Encabezado con título y botón cerrar."""
        return ft.Row(
            [
                ft.Text(titulo, size=18, weight="bold"),
                ft.IconButton(
                    ft.Icons.CLOSE,
                    on_click=lambda e: self.on_close(),
                ),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        )

    def _build_text_field(
        self, label: str, hint: str = "", required: bool = False, multiline: bool = False
    ) -> ft.TextField:
        """Crea un campo de texto estándar."""
        return ft.TextField(
            label=label,
            hint_text=hint,
            border="underline",
            filled=True,
            multiline=multiline,
            min_lines=1 if not multiline else 3,
            max_lines=1 if not multiline else 5,
        )

    def _build_dropdown(self, label: str, options: list) -> ft.Dropdown:
        """Crea un dropdown estándar."""
        return ft.Dropdown(
            label=label,
            options=[ft.dropdown.Option(opt) for opt in options],
            border="underline",
            filled=True,
        )

    def _build_date_field(self, label: str) -> ft.TextField:
        """Campo de fecha (formato YYYY-MM-DD)."""
        return ft.TextField(
            label=label,
            hint_text="YYYY-MM-DD",
            border="underline",
            filled=True,
        )

    def _build_button_row(self, guardar_callback: Callable, mostrar_siguiente: bool = True):
        """Fila de botones Guardar/Cancelar/Siguiente."""
        botones = [
            ft.ElevatedButton(
                "Guardar",
                on_click=guardar_callback,
                width=120,
            ),
            ft.TextButton(
                "Cancelar",
                on_click=lambda e: self.on_close(),
                width=120,
            ),
        ]
        if mostrar_siguiente:
            botones.append(
                ft.TextButton(
                    "Siguiente →",
                    on_click=lambda e: self._mostrar_siguiente(),
                    width=120,
                )
            )
        return ft.Row(botones, alignment=ft.MainAxisAlignment.CENTER, spacing=10)

    def _mostrar_siguiente(self):
        """Placeholder para ir al siguiente formulario."""
        pass


class HousingForm(ServiceFormContainer):
    """Formulario para servicios de HOUSING."""

    def __init__(self, manager: ServicesManager, on_save: Callable, on_close: Callable):
        super().__init__(manager, on_save, on_close)
        self.build_ui()

    def build_ui(self):
        """Construye la interfaz del formulario."""
        # Campos
        self.cod_serv = self._build_text_field("Código servicio", "ej: HOU00013")
        self.grupo = self._build_dropdown("Grupo", ["G1", "G2", "G3", "G4", "G5"])
        self.estado = self._build_dropdown("Estado", ["activo", "inactivo", "suspendido"])
        self.f_inicio = self._build_date_field("Fecha inicio")
        self.f_fin = self._build_date_field("Fecha fin")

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
                ft.Row([self.grupo, self.estado], spacing=10),
                ft.Row([self.f_inicio, self.f_fin], spacing=10),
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
        if not self.cod_serv.value or not self.grupo.value or not self.f_inicio.value:
            ft.snack_bar = ft.SnackBar(ft.Text("Llena los campos obligatorios"))
            return

        exito, msg = self.manager.add_housing(
            cod_serv=self.cod_serv.value,
            grupo=self.grupo.value,
            f_inicio=self.f_inicio.value,
            f_fin=self.f_fin.value,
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
        self.f_inicio.value = ""
        self.f_fin.value = ""
        self.ubicacion.value = ""
        self.rack.value = ""
        self.u_fisica.value = ""
        self.notas.value = ""


class InternetForm(ServiceFormContainer):
    """Formulario para servicios de INTERNET."""

    def __init__(self, manager: ServicesManager, on_save: Callable, on_close: Callable):
        super().__init__(manager, on_save, on_close)
        self.build_ui()

    def build_ui(self):
        """Construye la interfaz del formulario."""
        # Datos básicos
        self.cod_serv = self._build_text_field("Código servicio", "ej: I0247963")
        self.grupo = self._build_dropdown("Grupo", ["G1", "G2", "G3", "G4", "G5"])
        self.estado = self._build_dropdown("Estado", ["activo", "inactivo", "suspendido"])
        self.f_inicio = self._build_date_field("Fecha inicio")
        self.f_fin = self._build_date_field("Fecha fin")

        # Características
        self.bandwidth = self._build_text_field("Bandwidth", "ej: 25 MBPS")
        self.sdwan = ft.Checkbox(label="SDWAN activo", value=False)
        self.categoria = self._build_dropdown(
            "Categoría grupo",
            ["Enlaces principales", "Radares", "Paradas inteligentes"],
        )

        # Extremo A
        self.extremo_a_nombre = self._build_text_field(
            "Extremo A - Nombre", "ej: CAPULISPAMBA"
        )
        self.extremo_a_ubicacion = self._build_text_field(
            "Extremo A - Ubicación/Dirección", "ej: Calle X, Sector Y"
        )
        self.extremo_a_ip = self._build_text_field(
            "Extremo A - IP pública", "(vacío/pendiente)"
        )
        self.extremo_a_gps = self._build_text_field(
            "Extremo A - Coordenadas GPS", "(vacío/pendiente)"
        )

        # Extremo B
        self.extremo_b_nombre = self._build_text_field(
            "Extremo B - Nombre", "ej: ETAPA EP"
        )
        self.extremo_b_ubicacion = self._build_text_field(
            "Extremo B - Ubicación/Dirección", "ej: Central ETAPA"
        )
        self.extremo_b_ip = self._build_text_field(
            "Extremo B - IP pública", "(vacío/pendiente)"
        )
        self.extremo_b_gps = self._build_text_field(
            "Extremo B - Coordenadas GPS", "(vacío/pendiente)"
        )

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
                ft.Row([self.grupo, self.estado], spacing=10),
                ft.Row([self.f_inicio, self.f_fin], spacing=10),
                ft.Divider(),
                ft.Text("CARACTERÍSTICA DEL SERVICIO", size=14, weight="bold"),
                self.bandwidth,
                self.sdwan,
                self.categoria,
                ft.Divider(),
                ft.Text("EXTREMO A (Origen/Agencia)", size=14, weight="bold"),
                self.extremo_a_nombre,
                self.extremo_a_ubicacion,
                self.extremo_a_ip,
                self.extremo_a_gps,
                ft.Divider(),
                ft.Text("EXTREMO B (Destino/Proveedor)", size=14, weight="bold"),
                self.extremo_b_nombre,
                self.extremo_b_ubicacion,
                self.extremo_b_ip,
                self.extremo_b_gps,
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
            or not self.f_inicio.value
            or not self.extremo_a_nombre.value
            or not self.extremo_b_nombre.value
        ):
            # Mostrar error
            return

        exito, msg = self.manager.add_internet(
            cod_serv=self.cod_serv.value,
            grupo=self.grupo.value,
            f_inicio=self.f_inicio.value,
            f_fin=self.f_fin.value,
            bandwidth=self.bandwidth.value or "—",
            extremo_a_nombre=self.extremo_a_nombre.value,
            extremo_a_ubicacion=self.extremo_a_ubicacion.value,
            extremo_a_ip=self.extremo_a_ip.value or None,
            extremo_a_gps=self.extremo_a_gps.value or None,
            extremo_b_nombre=self.extremo_b_nombre.value,
            extremo_b_ubicacion=self.extremo_b_ubicacion.value,
            extremo_b_ip=self.extremo_b_ip.value or None,
            extremo_b_gps=self.extremo_b_gps.value or None,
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
        self.f_inicio.value = ""
        self.f_fin.value = ""
        self.bandwidth.value = ""
        self.sdwan.value = False
        self.extremo_a_nombre.value = ""
        self.extremo_a_ubicacion.value = ""
        self.extremo_a_ip.value = ""
        self.extremo_a_gps.value = ""
        self.extremo_b_nombre.value = ""
        self.extremo_b_ubicacion.value = ""
        self.extremo_b_ip.value = ""
        self.extremo_b_gps.value = ""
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
        self.grupo = self._build_dropdown("Grupo", ["G1", "G2", "G3", "G4", "G5"])
        self.estado = self._build_dropdown("Estado", ["activo", "inactivo", "suspendido"])
        self.f_inicio = self._build_date_field("Fecha inicio")
        self.f_fin = self._build_date_field("Fecha fin")

        # Características
        self.bandwidth = self._build_text_field("Bandwidth", "ej: 50 MBPS")
        self.categoria = self._build_dropdown(
            "Categoría grupo", ["Enlaces principales", "Radares", "Paradas inteligentes"]
        )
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
                ft.Row([self.grupo, self.estado], spacing=10),
                ft.Row([self.f_inicio, self.f_fin], spacing=10),
                ft.Divider(),
                ft.Text("CARACTERÍSTICA DEL SERVICIO", size=14, weight="bold"),
                self.bandwidth,
                self.categoria,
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
                self._build_button_row(self._guardar, mostrar_siguiente=True),
            ],
            spacing=10,
            scroll=ft.ScrollMode.AUTO,
        )

    def _guardar(self, e):
        """Valida y guarda el servicio."""
        if (
            not self.cod_serv.value
            or not self.grupo.value
            or not self.f_inicio.value
            or not self.extremo_a_ubicacion.value
        ):
            return

        exito, msg = self.manager.add_datos(
            cod_serv=self.cod_serv.value,
            grupo=self.grupo.value,
            f_inicio=self.f_inicio.value,
            f_fin=self.f_fin.value,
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
        self.f_inicio.value = ""
        self.f_fin.value = ""
        self.bandwidth.value = ""
        self.extremo_a_ubicacion.value = ""
        self.extremo_a_vlan.value = ""
        self.extremo_b_ubicacion.value = ""
        self.extremo_b_vlan.value = ""
        self.isp.value = ""
        self.notas.value = ""
