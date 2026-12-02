# =============================
# config/theme.py
# =============================
"""
Paleta de colores semántica de FACRET.

Para cambiar el tema completo de la app:
  1. Cambia SEED al nuevo color principal.
  2. Actualiza PRIMARY y PRIMARY_CONTAINER con los valores que genera
     el Material Theme Builder: https://m3.material.io/theme-builder

Regla de uso:
  - Usa nombres SEMÁNTICOS en código nuevo (PRIMARY, ON_SURFACE, OUTLINE…)
  - Los alias legacy (PRIMARY_BLUE, GREY_*) siguen funcionando para no
    romper código existente, pero evita usarlos en código nuevo.
"""
import flet as ft


class AppTheme:
    # ── Color semilla ──────────────────────────────────────────────────────
    # Paleta teal — evoca agua, va con la identidad de ETAPA (empresa agua Cuenca)
    # Para cambiar: edita SEED y los valores PRIMARY/PRIMARY_CONTAINER
    SEED = "#007a8c"

    # ── Primary ───────────────────────────────────────────────────────────
    # Acciones principales: botones, íconos activos, links, selección en sidebar
    PRIMARY           = "#0b5f78"   # teal oscuro
    ON_PRIMARY        = "#ffffff"   # texto/ícono SOBRE PRIMARY
    PRIMARY_CONTAINER = "#b8dde6"   # teal suave — hover, ítem seleccionado en sidebar

    # ── Secondary ─────────────────────────────────────────────────────────
    # Acentos, badges, estado activo secundario
    SECONDARY         = "#0097a7"   # teal medio
    ON_SECONDARY      = "#ffffff"
    SECONDARY_CONTAINER = "#ccedf1" # teal muy suave

    # ── Surface ───────────────────────────────────────────────────────────
    # Fondos de componentes (cards, sidebar, header)
    SURFACE           = "#ffffff"
    SURFACE_VARIANT   = "#f0f7f8"   # fondo de la página — blanco con tinte teal
    ON_SURFACE        = "#1a2b2e"   # texto principal
    ON_SURFACE_VARIANT = "#3d5a5e"  # texto secundario, placeholders, subtítulos

    # ── Outline ───────────────────────────────────────────────────────────
    # Bordes, separadores, dividers
    OUTLINE           = "#c2d8db"   # borde teal suave
    OUTLINE_VARIANT   = "#dce9eb"

    # ── Error / Success ───────────────────────────────────────────────────
    ERROR             = "#ba1a1a"
    ON_ERROR          = "#ffffff"
    SUCCESS           = "#1a7a4a"   # verde confirmación (logs de descarga exitosa)

    # ── Backward compat ───────────────────────────────────────────────────
    # Alias para código existente — en código NUEVO usa los nombres semánticos.
    PRIMARY_BLUE  = PRIMARY
    SURFACE_WHITE = SURFACE
    GREY_50       = SURFACE_VARIANT
    GREY_100      = "#e4eef0"
    GREY_200      = OUTLINE
    GREY_600      = ON_SURFACE_VARIANT
    GREY_800      = ON_SURFACE

    # ── Medidas (densidad de escritorio) ─────────────────────────────────
    # Un solo lugar para espacios, esquinas y tamaños de texto. Las páginas
    # nuevas usan estos nombres en vez de escribir números. Para que toda la
    # app sea más compacta o más amplia, se cambian aquí.
    ESPACIO_XS   = 4
    ESPACIO_S    = 8
    ESPACIO_M    = 12
    ESPACIO_L    = 16
    RADIO        = 4     # esquinas: casi rectas, estilo escritorio
    ALTO_FILA    = 30    # filas de listas de acciones
    TEXTO        = 13    # texto normal
    TEXTO_CHICO  = 11    # títulos de grupo, notas
    TEXTO_TITULO = 15    # título de página

    # ── Estilo "Expediente" ──────────────────────────────────────────────
    # Rasgos de interfaces de ficción (FUI), con moderación para que la app
    # siga siendo cómoda de leer en el trabajo diario.
    ACENTO         = "#E2612B"   # tomate: SOLO para lo elegido o lo que pide atención
    VELO           = ft.Colors.with_opacity(0.55, "#F1E9DA")   # crema detrás de diálogos y ventanas flotantes

    # Fuentes (familia Barlow, licencia OFL: assets/fonts/BARLOW_LICENSE.txt)
    FUENTE_TEXTO   = "barlow-texto"   # Barlow Medium: todo el texto de la app (ft.Theme.font_family)
    FUENTE_TITULOS = "barlow"         # Barlow Condensed SemiBold: títulos, grupos, menús
    FUENTE_NUMEROS = "Consolas"       # números, rutas y horas (de Windows, ancho fijo)
    FUENTES = {                       # gui.py las registra en page.fonts (rutas relativas a src/assets/)
        FUENTE_TEXTO:   "fonts/Barlow-Medium.ttf",
        FUENTE_TITULOS: "fonts/BarlowCondensed-SemiBold.ttf",
    }

    # ── Theme de Flet ─────────────────────────────────────────────────────

    @staticmethod
    def get_theme() -> ft.Theme:
        """Tema de Flet para TODA la app: letra, y aspecto por defecto de botones,
        diálogos, tooltips, divisores y barras de desplazamiento. Un control solo se
        ve distinto si su código lo pide expresamente (y eso es lo que vamos quitando)."""
        T = AppTheme
        recto = ft.RoundedRectangleBorder(radius=T.RADIO)
        return ft.Theme(
            color_scheme_seed=T.SEED,               # "#007a8c" teal
            visual_density=ft.VisualDensity.COMPACT,
            font_family=T.FUENTE_TEXTO,             # una línea: toda la app con Barlow
            filled_button_theme=ft.FilledButtonTheme(shape=recto),
            elevated_button_theme=ft.ElevatedButtonTheme(shape=recto),
            outlined_button_theme=ft.OutlinedButtonTheme(shape=recto),
            text_button_theme=ft.TextButtonTheme(shape=recto),
            dialog_theme=ft.DialogTheme(
                bgcolor=T.SURFACE,
                barrier_color=T.VELO,
                shape=ft.RoundedRectangleBorder(radius=T.RADIO * 2),
                elevation=2,
            ),
            tooltip_theme=ft.TooltipTheme(
                decoration=ft.BoxDecoration(bgcolor=ft.Colors.with_opacity(0.92, T.ON_SURFACE),
                                            border_radius=T.RADIO),
                text_style=ft.TextStyle(size=12, color=T.SURFACE, font_family=T.FUENTE_TEXTO),
                padding=ft.padding.symmetric(horizontal=T.ESPACIO_S, vertical=T.ESPACIO_XS),
                wait_duration=400,
            ),
            divider_theme=ft.DividerTheme(color=T.OUTLINE, thickness=1, space=1),
            scrollbar_theme=ft.ScrollbarTheme(thickness=6, radius=T.RADIO,
                                              thumb_color=ft.Colors.with_opacity(0.35, T.ON_SURFACE_VARIANT)),
        )

    # ── Estilos reutilizables ─────────────────────────────────────────────

    @staticmethod
    def get_card_style() -> dict:
        """Estilo estándar para tarjetas/panels."""
        return {
            "bgcolor": AppTheme.SURFACE,
            "border_radius": 12,
            "shadow": ft.BoxShadow(
                spread_radius=0,
                blur_radius=8,
                color=ft.Colors.with_opacity(0.1, ft.Colors.BLACK),
                offset=ft.Offset(0, 2),
            ),
        }

    @staticmethod
    def get_panel_style() -> dict:
        """Panel de escritorio: borde fino, esquinas casi rectas y sin sombra.
        Reemplaza a get_card_style() en las páginas que ya pasaron al estilo compacto."""
        return {
            "bgcolor": AppTheme.SURFACE,
            "border": ft.border.all(1, AppTheme.OUTLINE),
            "border_radius": AppTheme.RADIO,
        }

    @staticmethod
    def get_button_style() -> dict:
        """Estilo estándar para botones."""
        return {
            "style": ft.ButtonStyle(
                shape=ft.RoundedRectangleBorder(radius=8),
                padding=ft.padding.symmetric(horizontal=16, vertical=8),
            )
        }

    @staticmethod
    def avatar_style(initials: str, size: int = 32) -> ft.Container:
        """Genera un avatar circular con iniciales."""
        return ft.Container(
            content=ft.Text(
                initials.upper()[:2],
                size=size * 0.4,
                weight=ft.FontWeight.W_600,
                color=AppTheme.ON_PRIMARY,
            ),
            width=size,
            height=size,
            border_radius=size,
            bgcolor=AppTheme.PRIMARY,
            alignment=ft.alignment.center,
        )


# Alias para que el código existente que importa DriveTheme siga funcionando
DriveTheme = AppTheme
