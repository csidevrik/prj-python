"""
Base común de los formularios flotantes del Administrador de Servicios
(servicios, y catálogos: proveedores, contratos y ubicaciones).

Cada campo no deja escribir lo que no corresponde y muestra su error debajo (reglas en
`logic/validators.py`). Al guardar se revisa todo junto y, si algo falla, el mensaje queda visible.
"""

import flet as ft
from typing import Callable, Optional
from components.panel import check_field, form_dropdown, form_field, text_button
from config.theme import AppTheme as T
from logic import validators as val
from logic.services_manager import ServicesManager


class FormContainer(ft.Container):
    """Contenedor base: campos con validación, mensaje de error y botones Guardar/Cancelar."""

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

    def _build_date_field(self, label: str, required: bool = False) -> ft.TextField:
        """Fecha AAAA-MM-DD: solo se escriben números y los guiones se ponen solos."""
        return self._build_text_field(label, "AAAA-MM-DD", required=required,
                                      formatter=val.format_date_input, validator=val.validate_date)

    def _build_digits_field(self, label: str, hint: str = "", max_len: int = 6,
                            validator=None) -> ft.TextField:
        """Campo que solo acepta números."""
        return self._build_text_field(label, hint, formatter=lambda t: val.format_digits(t, max_len),
                                      validator=validator)

    def _build_dropdown(self, label: str, options: list) -> ft.Dropdown:
        """Lista desplegable con el estilo de la app (components/panel.py)."""
        return form_dropdown(label, options)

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

    def _check_fields(self) -> bool:
        """Revisa todos los campos con validación (todos, no solo hasta el primer error)."""
        return all([check_field(f) for f in self._fields])

    @staticmethod
    def _check_required_dropdown(dropdown: ft.Dropdown) -> bool:
        """Una lista desplegable obligatoria: marca el error si no se eligió nada."""
        dropdown.error_text = None if dropdown.value else "Obligatorio"
        if dropdown.page:
            dropdown.update()
        return bool(dropdown.value)

    def _report(self, ok: bool) -> bool:
        """Muestra el mensaje general si algo falló, o lo oculta si todo está bien."""
        if ok:
            self._clear_status()
        else:
            self._show_error("Revisa los campos marcados: falta algo obligatorio o hay datos no válidos.")
        return ok

    def _finish(self, ok: bool, message: str):
        """Cierra el guardado: si el gestor rechazó el registro o no se pudo escribir el archivo, lo dice."""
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

    @staticmethod
    def _text(field: ft.TextField) -> str:
        """Lo escrito en el campo, sin espacios sobrantes."""
        return val.clean_text(field.value)

    def _optional(self, field: ft.TextField) -> Optional[str]:
        return self._text(field) or None
