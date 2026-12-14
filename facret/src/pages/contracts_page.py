"""
Página: Contratos ETAPA
Gestiona servicios del contrato con panel flotante para agregar nuevos servicios.
Usa componentes y estilos de components/panel.py y config/theme.py (R13, R14).
"""

import flet as ft
from logic.services_manager import ServicesManager
from components.services_form import HousingForm, InternetForm, DatosForm
from components.panel import floating_window, page_header, search_box, text_button
from config.theme import AppTheme as T


class ContractsPage:
    """Página de administración de contratos ETAPA y servicios."""

    def __init__(self, page: ft.Page):
        self.page = page
        self.manager = ServicesManager()
        self.selected_service = None

    def build(self) -> ft.Control:
        """Construye la interfaz de la página."""
        # Encabezado de página (usando componente reutilizable)
        header = page_header(
            "law",
            "Contratos ETAPA",
            f"Total: {self.manager.get_total_servicios()} servicios",
            extra=text_button("add", "Administrador de Servicios", self._abrir_menu_agregar),
        )

        search_container, self.search_box = search_box(
            "Buscar por agencia, código, grupo, estado...", self._filtrar_tabla
        )

        # Tabla de servicios
        self.table = ft.DataTable(
            columns=[
                ft.DataColumn(ft.Text("Código", size=T.TEXT_SMALL)),
                ft.DataColumn(ft.Text("Tipo", size=T.TEXT_SMALL)),
                ft.DataColumn(ft.Text("Grupo", size=T.TEXT_SMALL)),
                ft.DataColumn(ft.Text("Ubicación/Extremo A", size=T.TEXT_SMALL)),
                ft.DataColumn(ft.Text("Estado", size=T.TEXT_SMALL)),
            ],
            rows=[],
            border=ft.border.all(1, T.OUTLINE),
        )

        self._actualizar_tabla()

        # Panel de detalles (usando colores de tema)
        self.detail_panel = ft.Container(
            content=ft.Column(
                [ft.Text("Selecciona un servicio", size=T.TEXT)],
                scroll=ft.ScrollMode.AUTO,
            ),
            bgcolor=T.SURFACE_VARIANT,
            border_radius=T.RADIUS,
            padding=T.SPACE_M,
            width=350,
        )

        # Layout principal: tabla + detalles
        main_layout = ft.Row(
            [
                ft.Container(self.table, expand=True),
                self.detail_panel,
            ],
            spacing=T.SPACE_M,
        )

        content = ft.Column(
            [
                ft.Container(content=search_container, padding=T.SPACE_M, bgcolor=T.SURFACE),
                ft.Divider(height=1, color=T.OUTLINE),
                ft.Container(content=main_layout, padding=T.SPACE_M, expand=True),
            ],
            spacing=0,
            expand=True,
        )

        return ft.Container(
            content=ft.Column(
                [header, ft.Divider(height=1, color=T.OUTLINE), content],
                spacing=0,
                expand=True,
            ),
            expand=True,
            bgcolor=T.SURFACE_VARIANT,
        )

    def _actualizar_tabla(self):
        """Actualiza la tabla con todos los servicios."""
        self.table.rows.clear()
        for servicio in self.manager.servicios:
            ubicacion = ""
            if servicio["tipo"] == "HOUSING":
                ubicacion = servicio["detalles"].get("ubicacion", "")[:30]
            elif servicio["tipo"] == "INTERNET":
                ubicacion = servicio["detalles"]["extremo_a"].get("nombre", "")[:30]
            elif servicio["tipo"] == "DATOS":
                ubicacion = servicio["detalles"]["extremo_a"].get("ubicacion", "")[:30]

            row = ft.DataRow(
                cells=[
                    ft.DataCell(ft.Text(servicio["cod_serv"])),
                    ft.DataCell(ft.Text(servicio["tipo"])),
                    ft.DataCell(ft.Text(servicio["grupo"])),
                    ft.DataCell(ft.Text(ubicacion)),
                    ft.DataCell(ft.Text(servicio["estado"])),
                ],
                on_select_changed=lambda e, s=servicio: self._mostrar_detalle(s),
            )
            self.table.rows.append(row)
        self.page.update()

    def _filtrar_tabla(self, e):
        """Filtra la tabla según búsqueda."""
        query = self.search_box.value.lower()
        self.table.rows.clear()

        for servicio in self.manager.servicios:
            match = (
                query in servicio["cod_serv"].lower()
                or query in servicio["grupo"].lower()
                or query in servicio["tipo"].lower()
            )

            if match:
                ubicacion = ""
                if servicio["tipo"] == "HOUSING":
                    ubicacion = servicio["detalles"].get("ubicacion", "")[:30]
                elif servicio["tipo"] == "INTERNET":
                    ubicacion = servicio["detalles"]["extremo_a"].get("nombre", "")[:30]
                elif servicio["tipo"] == "DATOS":
                    ubicacion = servicio["detalles"]["extremo_a"].get("ubicacion", "")[:30]

                row = ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Text(servicio["cod_serv"])),
                        ft.DataCell(ft.Text(servicio["tipo"])),
                        ft.DataCell(ft.Text(servicio["grupo"])),
                        ft.DataCell(ft.Text(ubicacion)),
                        ft.DataCell(ft.Text(servicio["estado"])),
                    ],
                    on_select_changed=lambda e, s=servicio: self._mostrar_detalle(s),
                )
                self.table.rows.append(row)

        self.page.update()

    def _mostrar_detalle(self, servicio: dict):
        """Muestra detalles del servicio."""
        self.selected_service = servicio
        contenido = [
            ft.Text(
                f"{servicio['tipo']} - {servicio['cod_serv']}",
                weight="bold",
                size=14,
            )
        ]
        contenido.append(ft.Divider())
        contenido.append(ft.Text(f"Grupo: {servicio['grupo']}"))
        contenido.append(ft.Text(f"Estado: {servicio['estado']}"))
        contenido.append(ft.Text(f"F. Inicio: {servicio['f_inicio']}"))
        contenido.append(ft.Text(f"F. Fin: {servicio['f_fin']}"))

        if servicio.get("notas"):
            contenido.append(ft.Divider())
            contenido.append(ft.Text("Notas:", weight="bold", size=12))
            contenido.append(ft.Text(servicio["notas"], size=10))

        self.detail_panel.content = ft.Column(contenido, scroll=ft.ScrollMode.AUTO)
        self.page.update()

    def _abrir_menu_agregar(self, e):
        """Abre menú para elegir tipo de servicio."""
        def choose(tipo: str):
            self.page.close(chooser)
            self._abrir_formulario(tipo)

        chooser = ft.AlertDialog(
            modal=False,
            title=ft.Text("Tipo de servicio", size=T.TEXT_TITLE, color=T.ON_SURFACE),
            actions=[text_button("close", "Cancelar", lambda _: self.page.close(chooser))],
            content=ft.Column(
                [ft.ListTile(title=ft.Text(label, size=T.TEXT), on_click=lambda _, t=tipo: choose(t))
                 for tipo, label in (("HOUSING", "Housing"), ("INTERNET", "Internet"), ("DATOS", "Datos"))],
                tight=True,
            ),
            bgcolor=T.SURFACE,
            barrier_color=T.BACKDROP,
        )
        self.page.open(chooser)

    def _abrir_formulario(self, tipo: str):
        """Abre el formulario en una ventana flotante."""
        forms = {"HOUSING": HousingForm, "INTERNET": InternetForm, "DATOS": DatosForm}
        self.form_dialog = None

        def close():
            self.page.close(self.form_dialog)

        def saved(mensaje: str):
            self._actualizar_tabla()
            close()
            self.page.open(ft.SnackBar(ft.Text(mensaje)))

        formulario = forms[tipo](self.manager, saved, close)
        self.form_dialog = floating_window(
            self.page, f"Nuevo servicio: {tipo.capitalize()}", "Contrato", formulario,
            footer=ft.Container(), width=560, height=640,
        )
        self.page.open(self.form_dialog)
