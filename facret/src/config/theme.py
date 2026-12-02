# =============================
# config/theme.py
# =============================
"""
Estilo de FACRET en un solo lugar: colores, paletas, fuentes, medidas y el
tema de Flet para toda la app.

Paletas:
  - PALETTES es la lista que muestra Configuración. "FACRET" (turquesa) es la
    predeterminada y sus colores son los valores iniciales de AppTheme.
  - AppTheme.apply_palette(name) cambia TODOS los colores de una vez
    (también los alias legacy). Configuración guarda el nombre en
    facs_config.json ("paleta") y gui.py la aplica al arrancar.
  - Para agregar una paleta: un dict más en PALETTES con las mismas claves.
  - ACCENT (tomate) y BACKDROP (velo crema) son del estilo "Expediente": no cambian con la paleta.

Regla de uso:
  - Usa nombres SEMÁNTICOS en código nuevo (PRIMARY, ON_SURFACE, OUTLINE…)
  - Los alias legacy (PRIMARY_BLUE, GREY_*) siguen funcionando para no
    romper código existente, pero evita usarlos en código nuevo.
"""
import flet as ft

DEFAULT_PALETTE = "FACRET"

# Cada paleta define todos los colores que dependen del tono principal.
#   seed: semilla del esquema Material de Flet · primary: botones, íconos, enlaces
#   primary_container: fondo suave de lo activo · secondary(+_container): acentos secundarios
#   surface_variant: fondo de página · soft_background: franjas y bloques muy claros
#   on_surface(+_variant): texto principal y secundario · outline(+_variant): bordes y divisores
PALETTES = [
    {"name": "FACRET", "desc": "Turquesa · predeterminada",
     "seed": "#007a8c", "primary": "#0b5f78", "primary_container": "#b8dde6",
     "secondary": "#0097a7", "secondary_container": "#ccedf1",
     "surface_variant": "#f0f7f8", "soft_background": "#e4eef0",
     "on_surface": "#1a2b2e", "on_surface_variant": "#3d5a5e",
     "outline": "#c2d8db", "outline_variant": "#dce9eb"},
    {"name": "Google Blue", "desc": "Clásico y familiar",
     "seed": "#1a73e8", "primary": "#1a73e8", "primary_container": "#d3e3fd",
     "secondary": "#4285f4", "secondary_container": "#e8f0fe",
     "surface_variant": "#f1f5fb", "soft_background": "#e6edf8",
     "on_surface": "#202124", "on_surface_variant": "#5f6368",
     "outline": "#c7d3e6", "outline_variant": "#e0e7f1"},
    {"name": "Teal Verde", "desc": "Fresco y profesional",
     "seed": "#0d9488", "primary": "#0d9488", "primary_container": "#ccfbf1",
     "secondary": "#14b8a6", "secondary_container": "#e6fbf7",
     "surface_variant": "#f0faf8", "soft_background": "#e2f4f0",
     "on_surface": "#134e4a", "on_surface_variant": "#3f6b67",
     "outline": "#b8e0da", "outline_variant": "#d9efeb"},
    {"name": "Índigo", "desc": "Moderno y creativo",
     "seed": "#4f46e5", "primary": "#4f46e5", "primary_container": "#e0e7ff",
     "secondary": "#6366f1", "secondary_container": "#eef2ff",
     "surface_variant": "#f5f6fd", "soft_background": "#eaecfa",
     "on_surface": "#1e1b4b", "on_surface_variant": "#4b4a73",
     "outline": "#c9cdf2", "outline_variant": "#e2e4f8"},
    {"name": "Navy Slate", "desc": "Serio e institucional",
     "seed": "#1e40af", "primary": "#1e40af", "primary_container": "#dbeafe",
     "secondary": "#3b5bcc", "secondary_container": "#e8effc",
     "surface_variant": "#f2f5fa", "soft_background": "#e6ecf5",
     "on_surface": "#1e3a5f", "on_surface_variant": "#475569",
     "outline": "#c6d2e3", "outline_variant": "#e1e8f1"},
    {"name": "Emerald", "desc": "Natural y calmado",
     "seed": "#059669", "primary": "#059669", "primary_container": "#d1fae5",
     "secondary": "#10b981", "secondary_container": "#e7f9f0",
     "surface_variant": "#f1f9f5", "soft_background": "#e3f3eb",
     "on_surface": "#064e3b", "on_surface_variant": "#3e6b5a",
     "outline": "#bfe3d3", "outline_variant": "#ddf0e7"},
    {"name": "Rose", "desc": "Cálido y cercano",
     "seed": "#e11d48", "primary": "#e11d48", "primary_container": "#ffe4e6",
     "secondary": "#f43f5e", "secondary_container": "#fff0f2",
     "surface_variant": "#fdf4f5", "soft_background": "#f9e7ea",
     "on_surface": "#4c0519", "on_surface_variant": "#7a3a48",
     "outline": "#f1c4cc", "outline_variant": "#f8e1e5"},
]


class AppTheme:
    # Valores iniciales = paleta "FACRET" (PALETTES[0]); apply_palette() los reemplaza.
    # Una prueba verifica que coincidan (tests/test_theme.py).
    ACTIVE_PALETTE = DEFAULT_PALETTE

    # ── Color semilla ──────────────────────────────────────────────────────
    # Paleta teal — evoca agua, va con la identidad de ETAPA (empresa agua Cuenca)
    # Para cambiar colores: edita la paleta en PALETTES (arriba), no estos valores.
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
    SOFT_BACKGROUND   = "#e4eef0"   # franjas y bloques muy claros (barra de carpeta, buscador)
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
    WINDOW_CLOSE_HOVER = "#C42B1C"  # rojo de Windows al pasar sobre "cerrar" (barra de título propia); no cambia con la paleta

    # ── Backward compat ───────────────────────────────────────────────────
    # Alias para código existente — en código NUEVO usa los nombres semánticos.
    PRIMARY_BLUE  = PRIMARY
    SURFACE_WHITE = SURFACE
    GREY_50       = SURFACE_VARIANT
    GREY_100      = SOFT_BACKGROUND
    GREY_200      = OUTLINE
    GREY_600      = ON_SURFACE_VARIANT
    GREY_800      = ON_SURFACE

    # ── Medidas (densidad de escritorio) ─────────────────────────────────
    # Un solo lugar para espacios, esquinas y tamaños de texto. Las páginas
    # nuevas usan estos nombres en vez de escribir números. Para que toda la
    # app sea más compacta o más amplia, se cambian aquí.
    SPACE_XS   = 4
    SPACE_S    = 8
    SPACE_M    = 12
    SPACE_L    = 16
    RADIUS        = 4     # esquinas: casi rectas, estilo escritorio
    ROW_HEIGHT    = 30    # filas de listas de acciones
    TEXT        = 13    # texto normal
    TEXT_SMALL  = 11    # títulos de grupo, notas
    TEXT_TITLE = 15    # título de página
    TEXT_FIGURE = 22   # cifra destacada (tarjetas de la página principal)

    # ── Estilo "Expediente" ──────────────────────────────────────────────
    # Rasgos de interfaces de ficción (FUI), con moderación para que la app
    # siga siendo cómoda de leer en el trabajo diario.
    ACCENT         = "#E2612B"   # tomate: SOLO para lo elegido o lo que pide atención
    BACKDROP           = ft.Colors.with_opacity(0.55, "#F1E9DA")   # crema detrás de diálogos y ventanas flotantes

    # Fuentes (familia Barlow, licencia OFL: assets/fonts/BARLOW_LICENSE.txt)
    FONT_TEXT   = "barlow-text"   # Barlow Medium: todo el texto de la app (ft.Theme.font_family)
    FONT_TITLES = "barlow-condensed"         # Barlow Condensed SemiBold: títulos, grupos, menús
    FONT_NUMBERS = "Consolas"       # números, rutas y horas (de Windows, ancho fijo)
    FONTS = {                       # gui.py las registra en page.fonts (rutas relativas a src/assets/)
        FONT_TEXT:   "fonts/Barlow-Medium.ttf",
        FONT_TITLES: "fonts/BarlowCondensed-SemiBold.ttf",
    }

    # ── Paletas ───────────────────────────────────────────────────────────

    @classmethod
    def palette(cls, name: str) -> dict:
        """La paleta con ese nombre; si no existe, la predeterminada."""
        return next((p for p in PALETTES if p["name"] == name),
                    next(p for p in PALETTES if p["name"] == DEFAULT_PALETTE))

    @classmethod
    def apply_palette(cls, name: str) -> str:
        """Cambia todos los colores que dependen de la paleta (y sus alias legacy).
        Devuelve el nombre aplicado (la predeterminada si `nombre` no existe).
        Después hay que asignar page.theme = get_theme() y reconstruir la vista."""
        p = cls.palette(name)
        cls.ACTIVE_PALETTE       = p["name"]
        cls.SEED                = p["seed"]
        cls.PRIMARY             = p["primary"]
        cls.PRIMARY_CONTAINER   = p["primary_container"]
        cls.SECONDARY           = p["secondary"]
        cls.SECONDARY_CONTAINER = p["secondary_container"]
        cls.SURFACE_VARIANT     = p["surface_variant"]
        cls.SOFT_BACKGROUND     = p["soft_background"]
        cls.ON_SURFACE          = p["on_surface"]
        cls.ON_SURFACE_VARIANT  = p["on_surface_variant"]
        cls.OUTLINE             = p["outline"]
        cls.OUTLINE_VARIANT     = p["outline_variant"]
        # Alias legacy: los usan componentes que todavía no pasaron a los nombres semánticos
        cls.PRIMARY_BLUE  = cls.PRIMARY
        cls.SURFACE_WHITE = cls.SURFACE
        cls.GREY_50       = cls.SURFACE_VARIANT
        cls.GREY_100      = cls.SOFT_BACKGROUND
        cls.GREY_200      = cls.OUTLINE
        cls.GREY_600      = cls.ON_SURFACE_VARIANT
        cls.GREY_800      = cls.ON_SURFACE
        return cls.ACTIVE_PALETTE

    # ── Theme de Flet ─────────────────────────────────────────────────────

    @staticmethod
    def get_theme() -> ft.Theme:
        """Tema de Flet para TODA la app: letra, y aspecto por defecto de botones,
        diálogos, tooltips, divisores y barras de desplazamiento. Un control solo se
        ve distinto si su código lo pide expresamente (y eso es lo que vamos quitando)."""
        T = AppTheme
        square = ft.RoundedRectangleBorder(radius=T.RADIUS)
        return ft.Theme(
            color_scheme_seed=T.SEED,               # "#007a8c" teal
            visual_density=ft.VisualDensity.COMPACT,
            font_family=T.FONT_TEXT,             # una línea: toda la app con Barlow
            filled_button_theme=ft.FilledButtonTheme(shape=square),
            elevated_button_theme=ft.ElevatedButtonTheme(shape=square),
            outlined_button_theme=ft.OutlinedButtonTheme(shape=square),
            text_button_theme=ft.TextButtonTheme(shape=square),
            dialog_theme=ft.DialogTheme(
                bgcolor=T.SURFACE,
                barrier_color=T.BACKDROP,
                shape=ft.RoundedRectangleBorder(radius=T.RADIUS * 2),
                elevation=2,
            ),
            # Tooltip estándar de Flet (fondo gris oscuro, letra blanca). No usar `decoration`
            # ni `text_style` aquí: en Flet 0.28 el fondo propio no se aplica y la letra queda
            # blanca sobre transparente. Solo se alarga la espera para que no aparezca al
            # cruzar una lista con el ratón.
            tooltip_theme=ft.TooltipTheme(wait_duration=800),
            divider_theme=ft.DividerTheme(color=T.OUTLINE, thickness=1, space=1),
            scrollbar_theme=ft.ScrollbarTheme(thickness=6, radius=T.RADIUS,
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
            "border_radius": AppTheme.RADIUS,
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
