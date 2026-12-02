"""Construye páginas y componentes sin abrir ventana.

No prueba cómo se ven: detecta errores de nombres y parámetros entre páginas
y componentes (p. ej. un parámetro renombrado en components/panel.py), que las
demás pruebas no tocan porque no construyen la interfaz."""
import flet as ft

from components.outlook_folder_picker import OutlookFolderPicker
from components.settings_panel import SettingsPanel
from pages import facs_downloader_page, facs_manager_page


class FakePage:
    """Lo mínimo de ft.Page que usan estas pantallas al construirse."""
    def __init__(self):
        self.data = {}
        self.opened = []

    def open(self, control):
        self.opened.append(control)

    def close(self, control):
        pass

    def update(self):
        pass


def _config(monkeypatch, tmp_path):
    cfg = {"carpeta_trabajo": str(tmp_path), "carpeta_outlook": r"Inbox\CONTRACT", "correo_remitente": "a@b.c"}
    for module in (facs_downloader_page, facs_manager_page):
        monkeypatch.setattr(module, "load_config", lambda: dict(cfg))
    monkeypatch.setattr(facs_downloader_page, "save_config", lambda c: cfg.update(c))
    return cfg


def test_facs_pages_build(monkeypatch, tmp_path):
    _config(monkeypatch, tmp_path)
    for cls in (facs_manager_page.FacsManagerPage, facs_downloader_page.FacsDownloaderPage):
        assert isinstance(cls(FakePage()).build(), ft.Control)


def test_download_source_dialog_and_folder_picker_open(monkeypatch, tmp_path):
    _config(monkeypatch, tmp_path)
    page = FakePage()
    downloader = facs_downloader_page.FacsDownloaderPage(page)
    downloader.build()
    downloader._edit_source(None)
    assert isinstance(page.opened[-1], ft.AlertDialog)

    # El selector arma su ventana flotante; la carga de Outlook va en un hilo aparte
    monkeypatch.setattr(OutlookFolderPicker, "_initial_load", lambda self: None)
    OutlookFolderPicker(page, r"Inbox\CONTRACT", on_select=lambda p: None).open()
    assert isinstance(page.opened[-1], ft.AlertDialog)


def test_settings_panel_builds():
    assert isinstance(SettingsPanel(FakePage()).build(), ft.Control)
