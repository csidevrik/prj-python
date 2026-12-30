# =============================
# pages/contracts_page.py
# =============================
import flet as ft
from config.theme import AppTheme as T
from components.icon import icon
from components.helpers import build_stat_chip
from components.panel import (floating_window, fui_label, group_separator, icon_button, key_value_row,
                              page_header, panel_title, search_box, single_column_page, text_button)
from components.catalog_forms import ContratoForm, ProveedorForm, UbicacionForm
from components.services_form import DatosForm, HousingForm, InternetForm
from logic.contracts_loader import load_servicios_flat
from logic.contracts_writer import update_servicio, add_evento
from logic.services_manager import ServicesManager
from models.models import EnlaceInternet, EnlaceDatos


# ── Helpers específicos de contracts ────────────────────────────────────────────

def _estado_color(estado: str) -> str:
    """Mapea estado a color."""
    return {
        "ACTIVE": T.SUCCESS,
        "CANCELED": T.ERROR,
    }.get(estado, T.ON_SURFACE_VARIANT)


def _op_color(estado_op: str) -> str:
    """Mapea estado operativo (UP/DOWN) a color."""
    return T.SUCCESS if estado_op == "UP" else T.ERROR


def _display_agencia(s) -> str:
    if isinstance(s, EnlaceInternet):
        ag = s.agencia
        return ag.nombre if ag else s.agencia_id
    ag_a = s.agencia_extremo_a
    ag_b = s.agencia_extremo_b
    nombre_a = ag_a.nombre if ag_a else s.extremo_a
    nombre_b = ag_b.nombre if ag_b else s.extremo_b
    return f"{nombre_a}  ↔  {nombre_b}"


def _matches(s, q: str) -> bool:
    q = q.lower()
    return (
        q in s.cod_serv.lower()
        or q in _display_agencia(s).lower()
        or q in s.grupo.lower()
        or q in s.estado.lower()
        or q in s.bandwidth.lower()
        or q in s.isp.lower()
    )


def _input_style() -> dict:
    """Estilo común de los campos del diálogo de edición."""
    return {
        "border_color": T.OUTLINE,
        "focused_border_color": T.PRIMARY,
        "label_style": ft.TextStyle(color=T.ON_SURFACE_VARIANT, size=T.TEXT_SMALL),
        "text_size": T.TEXT,
    }


def _cell(value: str, numeric: bool = False, color: str | None = None, bold: bool = False) -> ft.DataCell:
    """Celda de la tabla: códigos, montos y fechas en letra de ancho fijo."""
    return ft.DataCell(ft.Text(
        value, size=T.TEXT_SMALL if numeric else T.TEXT, color=color or T.ON_SURFACE,
        font_family=T.FONT_NUMBERS if numeric else None,
        weight=ft.FontWeight.W_600 if bold else None,
    ))


# Columnas de la tabla: (título, numérica)
_COLUMNS = [
    ("#", True), ("Estado", False), ("Grupo", False), ("SDWAN", False), ("COD_SERV", False),
    ("Bandwidth", False), ("Agencia / Enlace", False), ("$/mes", True), ("Op.", False),
    ("Vigencia", True), ("Inicio", False), ("Fin", False),
]

_DETAIL_WIDTH = 320


# ── Page ───────────────────────────────────────────────────────────────────────

class ContractsPage:
    def __init__(self, page: ft.Page):
        self.page = page
        self._servicios = load_servicios_flat()
        self._selected: EnlaceInternet | EnlaceDatos | None = None
        self._search_query = ""

        # ── controles que se actualizan en lugar de reconstruirse ──────────
        self._search, _ = search_box("Buscar por agencia, código, grupo, estado…", self._on_search)
        self._edit_btn = icon_button("edit", "Editar servicio", self._on_edit)
        self._del_btn = icon_button("trash", "Eliminar servicio", self._on_delete)
        self._set_selection_buttons(False, update=False)
        self._total_text = ft.Text("", size=T.TEXT_TITLE, weight=ft.FontWeight.W_600,
                                   color=T.PRIMARY, font_family=T.FONT_NUMBERS)

        # refs para actualizar partes de la UI sin reconstruir todo
        self._table_ref  = ft.Ref[ft.DataTable]()
        self._detail_ref = ft.Ref[ft.Container]()

    # ── Build ──────────────────────────────────────────────────────────────

    def build(self) -> ft.Control:
        total = sum(s.valor_mensual for s in self._servicios)
        return single_column_page(
            page_header("law", "Contratos ETAPA",
                        f"{len(self._servicios)} servicios  ·  total mensual ${total:,.2f}",
                        extra=text_button("add", "Administrador de Servicios", self._open_service_manager)),
            ft.Column(
                [
                    self._build_toolbar(),
                    ft.Row(
                        [
                            # tabla: siempre visible, se expande
                            ft.Container(content=self._build_table_card(), expand=True),
                            # detalle: a la derecha, aparece al seleccionar
                            self._build_detail_panel(),
                        ],
                        spacing=T.SPACE_M,
                        vertical_alignment=ft.CrossAxisAlignment.START,
                    ),
                ],
                spacing=T.SPACE_M,
                tight=True,
            ),
        )

    # ── Toolbar (search + CRUD) ────────────────────────────────────────────

    def _build_toolbar(self):
        return ft.Container(
            content=ft.Row(
                [
                    self._search,
                    text_button("add", "Agregar", self._on_add),
                    self._edit_btn,
                    self._del_btn,
                ],
                spacing=T.SPACE_S,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            **T.get_panel_style(),
            padding=ft.padding.symmetric(horizontal=T.SPACE_S, vertical=T.SPACE_XS),
        )

    def _set_selection_buttons(self, enabled: bool, update: bool = True):
        """Editar y Eliminar solo responden con un servicio elegido; apagados se ven tenues."""
        for btn in (self._edit_btn, self._del_btn):
            btn.disabled = not enabled
            btn.opacity = 1 if enabled else 0.35
            if update:
                btn.update()

    # ── Tabla ──────────────────────────────────────────────────────────────

    def _build_table_card(self):
        table = ft.DataTable(
            ref=self._table_ref,
            columns=[
                ft.DataColumn(ft.Text(title, size=T.TEXT_SMALL, weight=ft.FontWeight.W_600,
                                      color=T.ON_SURFACE_VARIANT), numeric=numeric)
                for title, numeric in _COLUMNS
            ],
            rows=self._build_rows(),
            heading_row_color=T.SOFT_BACKGROUND,
            heading_row_height=32,
            data_row_min_height=T.ROW_HEIGHT,
            data_row_max_height=T.ROW_HEIGHT + T.SPACE_S,
            horizontal_lines=ft.BorderSide(1, T.OUTLINE_VARIANT),
            column_spacing=T.SPACE_L,
        )
        self._refresh_total(update=False)

        return ft.Container(
            content=ft.Column(
                [
                    ft.Row([table], scroll=ft.ScrollMode.AUTO),
                    ft.Container(
                        content=ft.Row(
                            [ft.Container(expand=True), fui_label("Total mensual"), self._total_text],
                            spacing=T.SPACE_L,
                            vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        ),
                        padding=ft.padding.symmetric(horizontal=T.SPACE_L, vertical=T.SPACE_S),
                        bgcolor=T.SOFT_BACKGROUND,
                        border=ft.border.only(top=ft.BorderSide(1, T.OUTLINE)),
                    ),
                ],
                spacing=0,
            ),
            **T.get_panel_style(),
            clip_behavior=ft.ClipBehavior.HARD_EDGE,
        )

    def _filtered(self) -> list:
        return [s for s in self._servicios if not self._search_query or _matches(s, self._search_query)]

    def _refresh_total(self, update: bool = True):
        """Total mensual de los servicios visibles (cambia con la búsqueda)."""
        self._total_text.value = f"${sum(s.valor_mensual for s in self._filtered()):,.2f}"
        if update:
            self._total_text.update()

    def _build_rows(self) -> list[ft.DataRow]:
        rows = []
        for i, s in enumerate(self._filtered(), 1):
            is_sel = self._selected is s
            estado = _estado_color(s.estado)
            rows.append(
                ft.DataRow(
                    cells=[
                        _cell(str(i), numeric=True, color=T.ON_SURFACE_VARIANT),
                        ft.DataCell(ft.Container(
                            content=ft.Text(s.estado, size=T.TEXT_SMALL, color=estado,
                                            weight=ft.FontWeight.W_600),
                            bgcolor=ft.Colors.with_opacity(0.08, estado),
                            border_radius=T.RADIUS,
                            padding=ft.padding.symmetric(horizontal=T.SPACE_XS + 2, vertical=2),
                        )),
                        _cell(s.grupo),
                        _cell("SI" if s.sdwan else "NO",
                              color=T.PRIMARY if s.sdwan else T.ON_SURFACE_VARIANT),
                        _cell(s.cod_serv, numeric=True, color=T.PRIMARY, bold=True),
                        _cell(s.bandwidth),
                        _cell(_display_agencia(s)),
                        _cell(f"{s.valor_mensual:,.2f}", numeric=True),
                        _cell(s.estado_operativo, color=_op_color(s.estado_operativo), bold=True),
                        _cell(str(s.vigencia_meses), numeric=True),
                        _cell(s.fecha_inicio, numeric=True, color=T.ON_SURFACE_VARIANT),
                        _cell(s.fecha_fin, numeric=True, color=T.ON_SURFACE_VARIANT),
                    ],
                    selected=is_sel,
                    # Elegida: tinte tomate, como lo elegido en el resto de la app
                    color=ft.Colors.with_opacity(0.10, T.ACCENT) if is_sel else None,
                    on_select_changed=lambda e, svc=s: self._on_row_select(svc),
                )
            )
        return rows

    # ── Detail panel (derecha) ─────────────────────────────────────────────

    def _build_detail_panel(self) -> ft.Container:
        return ft.Container(
            ref=self._detail_ref,
            content=self._detail_content(),
            visible=self._selected is not None,
            width=_DETAIL_WIDTH,
            **T.get_panel_style(),
            padding=ft.padding.only(bottom=T.SPACE_S),
        )

    def _detail_content(self) -> ft.Control:
        s = self._selected
        if s is None:
            return ft.Container()

        if isinstance(s, EnlaceInternet):
            ag = s.agencia
            sections = [
                ("Agencia", [
                    ("ID",        s.agencia_id, True),
                    ("Nombre",    ag.nombre if ag else "—", False),
                    ("Dirección", ag.direccion if ag and ag.direccion else "—", False),
                    ("Tipo",      ag.tipo if ag else "—", False),
                ]),
                ("Servicio", [
                    ("Código",     s.cod_serv, True),
                    ("Bandwidth",  s.bandwidth, False),
                    ("SDWAN",      "Sí" if s.sdwan else "No", False),
                    ("ISP",        s.isp, False),
                    ("$/mes",      f"${s.valor_mensual:,.2f}", True),
                    ("Estado op.", s.estado_operativo, False),
                    ("Vigencia",   f"{s.vigencia_meses} meses", True),
                    ("Inicio",     s.fecha_inicio, True),
                    ("Fin",        s.fecha_fin, True),
                    ("Notas",      s.notas or "—", False),
                ]),
            ]
        else:
            ag_a = s.agencia_extremo_a
            ag_b = s.agencia_extremo_b
            sections = [
                ("Extremo A", [
                    ("ID",     s.extremo_a, True),
                    ("Nombre", ag_a.nombre if ag_a else "—", False),
                    ("Tipo",   ag_a.tipo if ag_a else "—", False),
                ]),
                ("Extremo B", [
                    ("ID",     s.extremo_b, True),
                    ("Nombre", ag_b.nombre if ag_b else "—", False),
                    ("Tipo",   ag_b.tipo if ag_b else "—", False),
                ]),
                ("Enlace de datos", [
                    ("Código",     s.cod_serv, True),
                    ("Bandwidth",  s.bandwidth, False),
                    ("ISP",        s.isp, False),
                    ("$/mes",      f"${s.valor_mensual:,.2f}", True),
                    ("Estado op.", s.estado_operativo, False),
                    ("Vigencia",   f"{s.vigencia_meses} meses", True),
                    ("Inicio",     s.fecha_inicio, True),
                    ("Fin",        s.fecha_fin, True),
                    ("Notas",      s.notas or "—", False),
                ]),
            ]

        body = []
        for n, (title, fields) in enumerate(sections):
            if n:
                body.append(group_separator())
            body.append(self._info_section(title, fields))

        close = icon_button("close", "Cerrar", lambda e: self._clear_selection())
        return ft.Column(
            [panel_title("info", "Detalle", close), *body],
            spacing=0,
            scroll=ft.ScrollMode.AUTO,
        )

    @staticmethod
    def _info_section(title: str, fields: list[tuple[str, str, bool]]) -> ft.Container:
        return ft.Container(
            content=ft.Column(
                [fui_label(title, color=T.PRIMARY),
                 *[key_value_row(label, value, numeric=numeric, label_width=80)
                   for label, value, numeric in fields]],
                spacing=T.SPACE_XS,
                tight=True,
            ),
            padding=ft.padding.symmetric(horizontal=T.SPACE_M, vertical=T.SPACE_S),
        )

    # ── Callbacks ──────────────────────────────────────────────────────────

    def _on_row_select(self, svc):
        self._selected = svc
        self._set_selection_buttons(True)
        self._table_ref.current.rows = self._build_rows()
        self._table_ref.current.update()
        self._detail_ref.current.content = self._detail_content()
        self._detail_ref.current.visible = True
        self._detail_ref.current.update()

    def _clear_selection(self):
        self._selected = None
        self._set_selection_buttons(False)
        self._table_ref.current.rows = self._build_rows()
        self._table_ref.current.update()
        self._detail_ref.current.visible = False
        self._detail_ref.current.update()

    def _on_search(self, e):
        self._search_query = e.control.value or ""
        self._table_ref.current.rows = self._build_rows()
        self._table_ref.current.update()
        self._refresh_total()

    # ── CRUD ───────────────────────────────────────────────────────────────

    def _on_add(self, e):
        self.page.snack_bar = ft.SnackBar(
            ft.Text("Agregar servicio — próximamente"),
            bgcolor=T.PRIMARY,
        )
        self.page.snack_bar.open = True
        self.page.update()

    # ── Administrador de servicios (servicios.json del contrato nuevo) ─────

    # Formularios del administrador: clave → (texto de la lista, título de la ventana, formulario, alto)
    _FORMS = {
        "HOUSING": ("Housing", "Nuevo servicio: Housing", HousingForm, 640),
        "INTERNET": ("Internet", "Nuevo servicio: Internet", InternetForm, 640),
        "DATOS": ("Datos", "Nuevo servicio: Datos", DatosForm, 640),
        "PROVEEDOR": ("Proveedor", "Nuevo proveedor", ProveedorForm, 560),
        "CONTRATO": ("Contrato", "Nuevo contrato", ContratoForm, 680),
        "UBICACION": ("Ubicación", "Nueva ubicación", UbicacionForm, 600),
    }

    def _open_service_manager(self, e):
        """Selector de lo que se va a registrar (servicio o catálogo); luego abre su formulario flotante."""
        def choose(key: str):
            self.page.close(chooser)
            self._open_service_form(key)

        def tile(key: str) -> ft.ListTile:
            return ft.ListTile(title=ft.Text(self._FORMS[key][0], size=T.TEXT),
                               on_click=lambda _, k=key: choose(k))

        chooser = ft.AlertDialog(
            modal=False,
            title=ft.Text("Administrador de Servicios", size=T.TEXT_TITLE, color=T.ON_SURFACE),
            content=ft.Column(
                [fui_label("Servicios"), *(tile(k) for k in ("HOUSING", "INTERNET", "DATOS")),
                 fui_label("Catálogos"), *(tile(k) for k in ("UBICACION", "PROVEEDOR", "CONTRATO"))],
                tight=True,
            ),
            actions=[text_button("close", "Cancelar", lambda _: self.page.close(chooser))],
            bgcolor=T.SURFACE,
            barrier_color=T.BACKDROP,
        )
        self.page.open(chooser)

    def _open_service_form(self, key: str):
        _, title, form_class, height = self._FORMS[key]
        dialog = None

        def close():
            self.page.close(dialog)

        def saved(mensaje: str):
            close()
            self.page.open(ft.SnackBar(ft.Text(mensaje)))

        form = form_class(ServicesManager(), saved, close)
        dialog = floating_window(
            self.page, title, "Contrato", form,
            footer=ft.Container(), width=560, height=height,
        )
        self.page.open(dialog)

    def _on_edit(self, e):
        if not self._selected:
            return
        self._open_edit_dialog(self._selected)

    def _on_delete(self, e):
        if not self._selected:
            return
        self._open_delete_dialog(self._selected)

    # ── Diálogo de edición ─────────────────────────────────────────────────

    def _open_edit_dialog(self, svc):
        # ── campos editables ──────────────────────────────────────────
        op_dropdown = ft.Dropdown(
            label="Estado operativo",
            value=svc.estado_operativo,
            options=[
                ft.dropdown.Option("UP",   "UP — Enlace activo"),
                ft.dropdown.Option("DOWN", "DOWN — Enlace caído"),
            ],
            **_input_style(),
        )
        ip_field = ft.TextField(
            label="IP pública",
            value=svc.ip_publica or "",
            hint_text="ej: 190.123.45.67",
            **_input_style(),
        )
        notas_field = ft.TextField(
            label="Notas",
            value=svc.notas or "",
            multiline=True,
            min_lines=2,
            max_lines=4,
            **_input_style(),
        )

        # ── sección agregar evento ────────────────────────────────────
        evento_fecha = ft.TextField(
            label="Fecha del evento",
            hint_text="YYYY-MM-DD",
            expand=True,
            **_input_style(),
        )
        evento_tipo = ft.Dropdown(
            label="Tipo",
            value="nota",
            options=[
                ft.dropdown.Option("nota",       "Nota"),
                ft.dropdown.Option("caida",      "Caída"),
                ft.dropdown.Option("restablecimiento", "Restablecimiento"),
                ft.dropdown.Option("mantenimiento",    "Mantenimiento"),
            ],
            expand=True,
            **_input_style(),
        )
        evento_desc = ft.TextField(
            label="Descripción del evento",
            multiline=True,
            min_lines=2,
            max_lines=3,
            **_input_style(),
        )
        evento_status = ft.Text("", size=T.TEXT_SMALL, color=T.SUCCESS)

        def _guardar_evento(e):
            desc = evento_desc.value.strip()
            if not desc:
                evento_status.value = "Escribe una descripción para el evento."
                evento_status.color = T.ERROR
                evento_status.update()
                return
            ok = add_evento(
                cod_serv=svc.cod_serv,
                tipo=evento_tipo.value,
                descripcion=desc,
                fecha=evento_fecha.value.strip() or None,
            )
            if ok:
                evento_fecha.value = ""
                evento_desc.value = ""
                evento_status.value = "Evento registrado."
                evento_status.color = T.SUCCESS
            else:
                evento_status.value = "Error al guardar el evento."
                evento_status.color = T.ERROR
            evento_fecha.update()
            evento_desc.update()
            evento_status.update()

        def _guardar_servicio(e):
            ok = update_servicio(
                cod_serv=svc.cod_serv,
                estado_operativo=op_dropdown.value,
                ip_publica=ip_field.value.strip(),
                notas=notas_field.value.strip(),
            )
            if ok:
                # actualiza el objeto en memoria para reflejar en UI sin recargar
                svc.estado_operativo = op_dropdown.value
                svc.ip_publica = ip_field.value.strip()
                svc.notas = notas_field.value.strip()
                self._table_ref.current.rows = self._build_rows()
                self._table_ref.current.update()
                self._detail_ref.current.content = self._detail_content()
                self._detail_ref.current.update()
            self.page.close(dlg)

        agencia_label = _display_agencia(svc)

        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Row(
                [
                    icon("edit", size=16, color=T.PRIMARY),
                    ft.Text("Editar", size=T.TEXT_TITLE, weight=ft.FontWeight.W_600),
                    ft.Text(svc.cod_serv, size=T.TEXT_TITLE, font_family=T.FONT_NUMBERS, color=T.PRIMARY),
                ],
                spacing=T.SPACE_S,
            ),
            content=ft.Container(
                width=480,
                content=ft.Column(
                    [
                        # ── referencia (solo lectura) ──────────────
                        ft.Container(
                            content=ft.Column(
                                [
                                    fui_label("Datos del contrato (solo lectura)"),
                                    ft.Row(
                                        [
                                            build_stat_chip("Agencia", agencia_label),
                                            build_stat_chip("Bandwidth", svc.bandwidth),
                                            build_stat_chip("$/mes", f"${svc.valor_mensual:,.2f}"),
                                            build_stat_chip("Grupo", svc.grupo),
                                        ],
                                        wrap=True, spacing=T.SPACE_XS + 2,
                                    ),
                                ],
                                spacing=T.SPACE_S, tight=True,
                            ),
                            bgcolor=T.SOFT_BACKGROUND,
                            border_radius=T.RADIUS,
                            padding=T.SPACE_M,
                        ),
                        # ── campos editables ───────────────────────
                        fui_label("Campos editables"),
                        op_dropdown,
                        ip_field,
                        notas_field,
                        group_separator(),
                        # ── agregar evento ─────────────────────────
                        fui_label("Registrar evento"),
                        ft.Row([evento_fecha, evento_tipo], spacing=T.SPACE_S),
                        evento_desc,
                        ft.Row(
                            [
                                evento_status,
                                ft.Container(expand=True),
                                text_button("add", "Agregar evento", _guardar_evento),
                            ],
                        ),
                    ],
                    spacing=T.SPACE_M,
                    scroll=ft.ScrollMode.AUTO,
                ),
            ),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda e: self.page.close(dlg)),
                ft.FilledButton("Guardar cambios", on_click=_guardar_servicio),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        self.page.open(dlg)

    # ── Diálogo de confirmación para eliminar ──────────────────────────────

    def _open_delete_dialog(self, svc):
        def _confirmar(e):
            self.page.close(dlg)
            self.page.snack_bar = ft.SnackBar(
                ft.Text("Eliminar servicio — próximamente (requiere lógica de escritura compleja)"),
                bgcolor=T.ON_SURFACE_VARIANT,
            )
            self.page.snack_bar.open = True
            self.page.update()

        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Row(
                [
                    icon("warning", size=16, color=T.ERROR),
                    ft.Text("Eliminar servicio", size=T.TEXT_TITLE,
                            weight=ft.FontWeight.W_600, color=T.ERROR),
                ],
                spacing=T.SPACE_S,
            ),
            content=ft.Text(
                f"¿Eliminar el servicio {svc.cod_serv} — {_display_agencia(svc)}?\n"
                "Esta acción no se puede deshacer.",
                size=T.TEXT,
            ),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda e: self.page.close(dlg)),
                ft.FilledButton("Eliminar", on_click=_confirmar,
                                style=ft.ButtonStyle(bgcolor=T.ERROR, color=T.ON_PRIMARY)),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        self.page.open(dlg)
