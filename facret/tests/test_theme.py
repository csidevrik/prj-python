"""Paletas de colores de config/theme.py."""
import pytest

from config.theme import DEFAULT_PALETTE, PALETTES, AppTheme

KEYS = {"name", "desc", "seed", "primary", "primary_container", "secondary", "secondary_container",
          "surface_variant", "soft_background", "on_surface", "on_surface_variant", "outline", "outline_variant"}


@pytest.fixture(autouse=True)
def back_to_default():
    yield
    AppTheme.apply_palette(DEFAULT_PALETTE)


def test_all_palettes_same_keys_unique_names():
    for p in PALETTES:
        assert set(p) == KEYS, p["name"]
    names = [p["name"] for p in PALETTES]
    assert len(names) == len(set(names))
    assert names[0] == DEFAULT_PALETTE


def test_initial_values_are_default_palette():
    """Evita que la clase y la paleta FACRET se desincronicen."""
    p = AppTheme.palette(DEFAULT_PALETTE)
    assert AppTheme.ACTIVE_PALETTE == DEFAULT_PALETTE
    assert (AppTheme.SEED, AppTheme.PRIMARY, AppTheme.PRIMARY_CONTAINER) == (p["seed"], p["primary"], p["primary_container"])
    assert (AppTheme.SECONDARY, AppTheme.SECONDARY_CONTAINER) == (p["secondary"], p["secondary_container"])
    assert (AppTheme.SURFACE_VARIANT, AppTheme.GREY_100) == (p["surface_variant"], p["soft_background"])
    assert (AppTheme.ON_SURFACE, AppTheme.ON_SURFACE_VARIANT) == (p["on_surface"], p["on_surface_variant"])
    assert (AppTheme.OUTLINE, AppTheme.OUTLINE_VARIANT) == (p["outline"], p["outline_variant"])


def test_apply_palette_changes_all_colors_and_aliases():
    assert AppTheme.apply_palette("Rose") == "Rose"
    assert AppTheme.PRIMARY == AppTheme.PRIMARY_BLUE == "#e11d48"
    assert AppTheme.SURFACE_VARIANT == AppTheme.GREY_50 == "#fdf4f5"
    assert AppTheme.OUTLINE == AppTheme.GREY_200 == "#f1c4cc"
    assert AppTheme.ON_SURFACE == AppTheme.GREY_800 == "#4c0519"
    assert AppTheme.get_theme().color_scheme_seed == "#e11d48"
    # El acento tomate y el velo son del estilo, no de la paleta
    assert AppTheme.ACCENT == "#E2612B"


def test_unknown_name_uses_default():
    AppTheme.apply_palette("Rose")
    assert AppTheme.apply_palette("No existe") == DEFAULT_PALETTE
    assert AppTheme.PRIMARY == "#0b5f78"
