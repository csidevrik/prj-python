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
        self.overlay = []
        self.width = 1200
        self.on_resize = None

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


def test_about_window_opens_and_copies_version_and_paths():
    from components import about_window
    from version import __version__
    page = FakePage()
    copied = []
    page.set_clipboard = copied.append
    window = about_window.AboutWindow(page)
    window.open()
    assert isinstance(page.opened[-1], ft.AlertDialog)

    window._copied.update = lambda: None          # el control no está en una ventana real
    window._copy(None)
    text = copied[-1]
    assert f"FACRET: {__version__}" in text
    assert "Configuración:" in text and "Registro:" in text
    assert "Codicons" not in text                 # los créditos no van al portapapeles


def test_home_page_builds_with_and_without_last_download(monkeypatch):
    from pages import home_page
    last = {"fecha": "01/12/2026 10:02", "correos": 103, "descargados": 206, "saltados": 12}
    for cfg in ({}, {"ultima_descarga": last}):
        monkeypatch.setattr(home_page, "load_config", lambda cfg=cfg: dict(cfg))
        assert isinstance(home_page.HomePage(FakePage()).build(), ft.Control)


def test_home_shortcuts_navigate_to_menu_pages(monkeypatch):
    from pages import home_page
    monkeypatch.setattr(home_page, "load_config", lambda: {})
    visited = []
    page = FakePage()
    page.data["on_navigate"] = visited.append
    home_page.HomePage(page)._navigate("contracts")
    assert visited == ["contracts"]


def test_sidebar_menu_scrolls_when_it_grows(monkeypatch, tmp_path):
    """Con muchas opciones, la lista del menú se desplaza en vez de quedar escondida bajo el pie."""
    from components import sidebar as sidebar_module
    from config.menu_config import MenuItem
    many = [MenuItem(key=f"p{n}", label=f"Página {n}", icon="file") for n in range(20)]
    monkeypatch.setattr(sidebar_module, "MENU_ITEMS", many)
    side = sidebar_module.DriveSidebarComponent(FakePage(), carpeta_trabajo=str(tmp_path))
    side.build()
    menu_area = next(c for c in side._container.content.controls
                     if isinstance(c, ft.Column) and side._nav_column in c.controls)
    assert menu_area.scroll == ft.ScrollMode.AUTO and menu_area.expand
    assert len(side._nav_column.controls) == 20


def test_search_menu_finds_pages_ignoring_case():
    from config.menu_config import search_menu
    assert [item.key for item, _ in search_menu("facs")] == ["my_drive", "gestion_facs"]
    assert search_menu("   ") == []
    assert search_menu("no-existe") == []


def test_header_search_lists_pages_and_enter_opens_the_first():
    from components.header.responsive_header import ResponsiveDriveHeader
    page = FakePage()
    header = ResponsiveDriveHeader(page)
    visited = []
    header.on_navigate = visited.append
    header.build()
    search = header.search_component
    assert search._card in page.overlay and not search._card.visible

    search.show_results("contra")
    assert search._card.visible and search._barrier.visible and len(search._results.controls) == 1
    search._on_submit(None)                 # Enter
    assert visited == ["contracts"]
    assert not search._card.visible and not search._barrier.visible and search.search_field.value == ""

    search.show_results("dow")
    search._barrier.on_click(None)          # clic fuera de la lista: se cierra sin abrir nada
    assert not search._card.visible and visited == ["contracts"]


def test_header_search_also_finds_settings_and_about(monkeypatch):
    from components.header import responsive_header
    page = FakePage()
    header = responsive_header.ResponsiveDriveHeader(page)
    visited, opened = [], []
    header.on_navigate = visited.append
    monkeypatch.setattr(responsive_header, "AboutWindow", lambda p: type("W", (), {"open": lambda s: opened.append(1)})())

    labels = lambda q: [e.label for e in header.search_entries(q)]
    assert labels("facs")[:2] == ["Download FACS", "Gestión FACS"]          # páginas primero
    assert "Configuración" in labels("ajustes")                              # por palabras extra
    assert labels("remitente") == ["Remitente"]
    header.search_entries("remitente")[0].on_select()
    header.search_entries("acerca")[0].on_select()
    assert visited == ["settings"] and opened == [1]


class FakeWindow:
    def __init__(self):
        self.maximized = False
        self.minimized = False
        self.on_event = None
        self.closed = False

    def close(self):
        self.closed = True


def _window_event(kind):
    from flet.core.page import WindowEventType
    return type("E", (), {"type": WindowEventType(kind)})()


def test_custom_title_bar_drags_the_window_and_has_window_buttons():
    from components.header.responsive_header import ResponsiveDriveHeader
    from components.icon import CODICONS
    page = FakePage()
    page.window = FakeWindow()
    header = ResponsiveDriveHeader(page, window_controls=True)
    row = header.build().content.controls
    drag_areas = [c for c in row if isinstance(c, ft.WindowDragArea)]
    assert len(drag_areas) == 2                                # la marca y el espacio antes de los botones
    assert isinstance(row[-1], ft.Row) and not isinstance(row[-1], ft.WindowDragArea)   # botones FUERA
    controls = header.window_controls
    assert page.window.on_event == controls._on_window_event

    controls._toggle_maximize(None)
    assert page.window.maximized is True
    controls._on_window_event(_window_event("maximize"))       # Windows confirma
    assert controls._max_glyph.value == chr(CODICONS["chrome-restore"])
    controls._on_window_event(_window_event("unmaximize"))     # p. ej. doble clic en la barra
    assert controls._max_glyph.value == chr(CODICONS["chrome-maximize"]) and not page.window.maximized

    controls._minimize(None)
    assert page.window.minimized is True
    controls._on_window_event(_window_event("restore"))
    assert page.window.minimized is False                       # el próximo "minimizar" vuelve a funcionar

    controls._close(None)
    assert page.window.closed


def test_header_without_custom_title_bar_is_a_plain_bar():
    from components.header.responsive_header import ResponsiveDriveHeader
    header = ResponsiveDriveHeader(FakePage())
    assert header.window_controls is None
    assert isinstance(header.build(), ft.Container)


def test_header_has_no_fake_badge_nor_unimplemented_tools():
    from components.header.responsive_header import ResponsiveDriveHeader
    tools = ResponsiveDriveHeader(FakePage()).tools_config
    assert [t.icon_name for t in tools] == ["gear", "bell"]
    assert all(not t.badge_count for t in tools)


def test_contracts_page_builds(monkeypatch):
    from pages import contracts_page
    monkeypatch.setattr(contracts_page, "load_servicios_flat", lambda: [])   # sin datos reales
    page = contracts_page.ContractsPage(FakePage())
    assert isinstance(page.build(), ft.Control)
    assert page._total_text.value == "$0.00"
    assert page._edit_btn.disabled and page._del_btn.disabled   # sin servicio elegido


def test_app_frame_builds(monkeypatch, tmp_path):
    """Header, barra de ruta, barra de carpeta y menú lateral."""
    from components import working_folder_panel
    from components.header.responsive_header import ResponsiveDriveHeader
    from components.sidebar import DriveSidebarComponent
    from components.toolbar import DriveToolbarComponent

    monkeypatch.setattr(working_folder_panel, "load_config", lambda: {"carpeta_trabajo": str(tmp_path)})
    page = FakePage()
    sidebar = DriveSidebarComponent(page, carpeta_trabajo=str(tmp_path))
    for control in (ResponsiveDriveHeader(page).build(),
                    DriveToolbarComponent(page, on_toggle_sidebar=None).build(),
                    working_folder_panel.WorkingFolderPanel(page).build(),
                    sidebar.build()):
        assert isinstance(control, ft.Control)
    sidebar.select("contracts")
    assert sidebar.selected_item == "contracts"
