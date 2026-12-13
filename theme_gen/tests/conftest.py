"""Shared test fixtures."""

from typing import cast

import pytest

from theme_gen.css.markdown_variables import build_css
from theme_gen.palette.theme import Theme
from theme_gen.pipeline import ThemeDocument, serialize_theme


@pytest.fixture(scope="session")
def light_theme() -> Theme:
    return Theme.create()


@pytest.fixture(scope="session")
def dark_theme() -> Theme:
    return Theme.create(is_dark=True)


@pytest.fixture(scope="session")
def theme_output(light_theme: Theme) -> ThemeDocument:
    """Shared light theme document for read-only assertions."""
    return serialize_theme(light_theme)


@pytest.fixture(scope="session")
def dark_theme_output(dark_theme: Theme) -> ThemeDocument:
    """Shared dark theme document for read-only assertions."""
    return serialize_theme(dark_theme)


@pytest.fixture(scope="session")
def markdown_variables_css(light_theme: Theme, dark_theme: Theme) -> str:
    return build_css(light=light_theme, dark=dark_theme)


@pytest.fixture(scope="session", params=["light", "dark"])
def theme_variant(request: pytest.FixtureRequest, light_theme: Theme, dark_theme: Theme) -> Theme:
    return dark_theme if cast("str", request.param) == "dark" else light_theme


@pytest.fixture(scope="session")
def variant_theme_output(
    theme_variant: Theme, theme_output: ThemeDocument, dark_theme_output: ThemeDocument
) -> ThemeDocument:
    return dark_theme_output if theme_variant.is_dark else theme_output
