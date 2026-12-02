# =============================
# gui.py
# =============================
import importlib
import flet as ft
from components.sidebar                      import DriveSidebarComponent
from components.toolbar                      import DriveToolbarComponent
from components.working_folder_panel         import WorkingFolderPanel
from components.header.responsive_header     import ResponsiveDriveHeader as ResponsiveHeaderComponent
from components.icon                         import FONTS
from config.theme                            import DriveTheme
from config.menu_config                      import ALL_ITEMS, MENU_ITEMS, LABEL_MAP
from logic.config_manager                    import config_problem, load_config
from logic.logger                            import get_logger
from version                                 import __version__

logger = get_logger(__name__)

# Barra de título propia: la de Windows se esconde y el header de FACRET hace de barra
# (arrastrar, doble clic para maximizar, minimizar/maximizar/cerrar), con los colores del tema.
# En False vuelve la barra normal de Windows sin tocar nada más.
CUSTOM_TITLE_BAR = True


def _load_page(page_class_path: str, flet_page: ft.Page) -> ft.Control:
    """
    Importa dinámicamente 'module.path.ClassName' y devuelve .build().
    Para registrar una nueva página solo hay que actualizar menu_config.py.
    """
    try:
        module_path, class_name = page_class_path.rsplit(".", 1)
        module = importlib.import_module(module_path)
        cls = getattr(module, class_name)
        return cls(flet_page).build()
    except Exception:
        logger.exception("No se pudo abrir la página %s", page_class_path)
        raise


def _placeholder_page(key: str) -> ft.Control:
    """Vista por defecto para secciones aún no implementadas."""
    label = LABEL_MAP.get(key, key)
    return ft.Container(
        content=ft.Column(
            [
                ft.Icon(ft.Icons.CONSTRUCTION, size=64, color=DriveTheme.GREY_200),
                ft.Text(
                    f"«{label}»",
                    size=18,
                    weight=ft.FontWeight.W_500,
                    color=DriveTheme.GREY_600,
                ),
                ft.Text("Sección en construcción", size=13, color=DriveTheme.GREY_600),
            ],
            alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=12,
        ),
        expand=True,
        alignment=ft.alignment.center,
        bgcolor=DriveTheme.GREY_50,
    )


def run_drive_gui():
    def main(page: ft.Page):
        logger.info("FACRET %s iniciando", __version__)
        page.title = "FACRET"
        page.window.icon = "../assets/favicon.ico"
        page.window.width = 1200
        page.window.height = 800
        page.window.title_bar_hidden = CUSTOM_TITLE_BAR
        page.padding = 0
        page.spacing = 0
        page.theme_mode = ft.ThemeMode.LIGHT
        # Paleta guardada en Configuración (o la predeterminada), antes de construir nada
        palette = DriveTheme.apply_palette(load_config().get("paleta", ""))
        logger.info("Paleta de colores: %s", palette)
        page.theme = DriveTheme.get_theme()
        page.fonts = {**FONTS, **DriveTheme.FONTS}   # íconos (components/icon.py) + Barlow (theme.py)

        # ctx guarda referencias mutables a los componentes activos.
        # on_navigate cierra sobre ctx para siempre usar la instancia actual.
        ctx: dict = {}

        def on_navigate(key: str):
            logger.info("Página abierta: %s", LABEL_MAP.get(key, key))
            ctx["toolbar"].update_breadcrumb(key)
            ctx["sidebar"].select(key)   # el menú marca la página aunque se llegue desde otro lado
            item = next((m for m in ALL_ITEMS if m.key == key), None)
            if item and item.page_class:
                ctx["content_area"].content = _load_page(item.page_class, page)
            else:
                ctx["content_area"].content = _placeholder_page(key)
            ctx["content_area"].update()

        def rebuild():
            """Reconstruye todos los componentes con los colores actuales de AppTheme.
            Se llama al iniciar y cada vez que el usuario cambia el tema."""
            page.overlay.clear()   # limpia FilePickers de páginas dinámicas
            header  = ResponsiveHeaderComponent(page, window_controls=CUSTOM_TITLE_BAR)
            # Pasar carpeta_trabajo al sidebar para mostrar estadísticas
            config = load_config()
            carpeta_trabajo = config.get("carpeta_trabajo", "")
            logger.info("Ventana armada - carpeta de trabajo: %s", carpeta_trabajo or "(sin elegir)")
            sidebar = DriveSidebarComponent(page, carpeta_trabajo=carpeta_trabajo)
            toolbar = DriveToolbarComponent(page, on_toggle_sidebar=sidebar._toggle_sidebar)
            working_folder = WorkingFolderPanel(page)

            content_area = ft.Container(
                content=_load_page("pages.home_page.HomePage", page),
                expand=True,
                bgcolor=DriveTheme.SURFACE_VARIANT,
            )

            ctx["header"]          = header
            ctx["sidebar"]         = sidebar
            ctx["toolbar"]         = toolbar
            ctx["working_folder"]  = working_folder
            ctx["content_area"]    = content_area

            sidebar.on_nav_change = on_navigate
            header.on_navigate    = on_navigate

            main_layout = ft.Column(
                [
                    header.build(),
                    toolbar.build(),
                    working_folder.build(),
                    ft.Row(
                        [sidebar.build(), content_area],
                        spacing=0,
                        expand=True,
                    ),
                ],
                spacing=0,
                expand=True,
            )

            page.controls.clear()
            page.controls.append(main_layout)
            page.update()

        # Función para actualizar solo el sidebar y panel (sin reconstruir toda la UI)
        def update_sidebar_only():
            """Actualiza sidebar y panel de carpeta cuando cambia la carpeta de trabajo."""
            if "sidebar" not in ctx:
                return  # Componentes aún no están creados
            config = load_config()
            new_carpeta = config.get("carpeta_trabajo", "")
            logger.info("Carpeta de trabajo cambiada a: %s", new_carpeta or "(vacía)")
            ctx["sidebar"].carpeta_trabajo = new_carpeta
            # Actualizar solo la sección de almacenamiento del sidebar
            ctx["sidebar"].refresh_storage_section()
            # Actualizar el panel de carpeta de trabajo
            if "working_folder" in ctx:
                ctx["working_folder"].update()

        # Exponer callbacks a las páginas vía page.data
        page.data = {
            "on_theme_change":  rebuild,
            "on_config_change": update_sidebar_only,  # Solo actualiza sidebar, no toda la UI
            "on_navigate":      on_navigate,
        }

        rebuild()
        _warn_config_problem(page)

    ft.app(target=main, assets_dir="assets")


def _warn_config_problem(page: ft.Page):
    """Si al arrancar hubo que recuperar la configuración (archivo dañado), se avisa una vez."""
    problem = config_problem()
    if not problem:
        return
    dlg = ft.AlertDialog(
        modal=True,
        title=ft.Text("Configuración recuperada", size=DriveTheme.TEXT_TITLE, weight=ft.FontWeight.W_600),
        content=ft.Text(problem, size=DriveTheme.TEXT, selectable=True, width=460),
        actions=[ft.FilledButton("Entendido", on_click=lambda e: page.close(dlg))],
        actions_alignment=ft.MainAxisAlignment.END,
    )
    page.open(dlg)
