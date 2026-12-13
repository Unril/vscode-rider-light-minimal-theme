"""Tests for UI sections and ColorMapComposition."""

import re
from collections.abc import Callable
from pathlib import Path

import pytest

from theme_gen.core.tcol import TCol
from theme_gen.palette.theme import Theme
from theme_gen.pipeline import UI_SECTIONS, ThemeDocument
from theme_gen.ui.base import BaseSection
from theme_gen.ui.composer import ColorMapComposition
from theme_gen.ui.protocol import UISection
from theme_gen.ui.symbols import SymbolSection
from theme_gen.ui.terminal import TerminalSection

HEX_RE = re.compile(r"^#[0-9A-Fa-f]{6}([0-9A-Fa-f]{2})?$")

_SYMBOL_ICON_COUNT = 33
_MIN_TOTAL_COLORS = 200


@pytest.fixture
def all_sections() -> list[UISection]:
    return [cls() for cls in UI_SECTIONS]


@pytest.fixture
def composition(all_sections: list[UISection]) -> ColorMapComposition:
    return ColorMapComposition(all_sections)


class TestUISections:
    @pytest.mark.parametrize("section_cls", UI_SECTIONS)
    def test_returns_dict(self, section_cls: Callable[[], UISection], theme_variant: Theme) -> None:
        colors = section_cls().build(theme_variant)
        assert isinstance(colors, dict)
        assert len(colors) > 0

    @pytest.mark.parametrize("section_cls", UI_SECTIONS)
    def test_values_are_tcol(self, section_cls: Callable[[], UISection], theme_variant: Theme) -> None:
        colors = section_cls().build(theme_variant)
        for key, val in colors.items():
            assert isinstance(val, TCol), f"{key}: expected TCol, got {type(val)}"

    @pytest.mark.parametrize("section_cls", UI_SECTIONS)
    def test_tcol_hex_is_valid(self, section_cls: Callable[[], UISection], theme_variant: Theme) -> None:
        colors = section_cls().build(theme_variant)
        for key, val in colors.items():
            assert HEX_RE.match(val.hex), f"{key}: invalid hex '{val.hex}'"

    @pytest.mark.parametrize("section_cls", UI_SECTIONS)
    def test_keys_are_nonempty_strings(self, section_cls: Callable[[], UISection], theme_variant: Theme) -> None:
        colors = section_cls().build(theme_variant)
        for key in colors:
            assert isinstance(key, str)
            assert len(key) > 0

    def test_symbol_section_has_expected_icon_count(self, theme_variant: Theme) -> None:
        colors = SymbolSection().build(theme_variant)
        assert len(colors) == _SYMBOL_ICON_COUNT


class TestColorMapComposition:
    def test_build_returns_dict(self, composition: ColorMapComposition, theme_variant: Theme) -> None:
        colors = composition.build(theme_variant)
        assert isinstance(colors, dict)

    def test_total_key_count_reasonable(self, composition: ColorMapComposition, theme_variant: Theme) -> None:
        colors = composition.build(theme_variant)
        assert len(colors) >= _MIN_TOTAL_COLORS

    def test_all_values_are_tcol(self, composition: ColorMapComposition, theme_variant: Theme) -> None:
        colors = composition.build(theme_variant)
        for key, val in colors.items():
            assert isinstance(val, TCol), f"{key}: expected TCol"

    def test_all_hex_values_valid(self, composition: ColorMapComposition, theme_variant: Theme) -> None:
        colors = composition.build(theme_variant)
        for key, val in colors.items():
            assert HEX_RE.match(val.hex), f"{key}: invalid hex '{val.hex}'"

    def test_build_returns_non_empty(self, composition: ColorMapComposition, theme_variant: Theme) -> None:
        colors = composition.build(theme_variant)
        assert len(colors) > 0

    def test_detects_duplicate_keys(self, theme_variant: Theme) -> None:
        class DuplicateSection:
            def build(
                self,
                theme: Theme,  # noqa: ARG002  # pyright: ignore[reportUnusedParameter]
            ) -> dict[str, TCol]:
                return {"foreground": TCol("#000000")}

        comp = ColorMapComposition([BaseSection(), DuplicateSection()])
        with pytest.raises(ValueError, match="Duplicate color key"):
            _ = comp.build(theme_variant)

    def test_required_root_keys_present(self, composition: ColorMapComposition, theme_variant: Theme) -> None:
        colors = composition.build(theme_variant)
        for key in [
            "foreground",
            "editor.background",
            "editor.foreground",
            "statusBar.background",
            "titleBar.activeBackground",
        ]:
            assert key in colors, f"Missing required key: {key}"

    def test_theme_omits_unregistered_colors(self, composition: ColorMapComposition, theme_variant: Theme) -> None:
        colors = composition.build(theme_variant)
        assert "markdown.extension.editor.codeSpan.border" not in colors
        assert "panelTitle.activeBackground" not in colors

    def test_chat_line_counts_are_translucent(self, composition: ColorMapComposition, theme_variant: Theme) -> None:
        colors = composition.build(theme_variant)
        for key in ("chat.linesAddedForeground", "chat.linesRemovedForeground"):
            assert 0.0 < TCol(colors[key].hex).a < 1.0, key

    def test_terminal_selection_preserves_ansi_foregrounds(self, theme_variant: Theme) -> None:
        colors = TerminalSection().build(theme_variant)
        assert "terminal.selectionBackground" in colors
        assert "terminal.selectionForeground" not in colors


class TestTerminalDark:
    def test_terminal_section_builds_with_dark_theme(self, dark_theme: Theme) -> None:
        colors = TerminalSection().build(dark_theme)
        assert isinstance(colors, dict)
        assert len(colors) > 0

    def test_all_ansi_colors_valid_hex(self, dark_theme: Theme) -> None:
        colors = TerminalSection().build(dark_theme)
        ansi_keys = [k for k in colors if k.startswith("terminal.ansi")]
        assert len(ansi_keys) == 16  # noqa: PLR2004
        for key in ansi_keys:
            assert isinstance(colors[key], TCol)
            assert HEX_RE.match(colors[key].hex), f"{key}: invalid hex '{colors[key].hex}'"


_CONTRAST_PAIRS = (
    ("button.foreground", None, "button.background"),
    ("button.foreground", None, "button.hoverBackground"),
    ("button.secondaryForeground", None, "button.secondaryBackground"),
    ("button.secondaryForeground", None, "button.secondaryHoverBackground"),
    ("badge.foreground", None, "badge.background"),
    ("activityBarBadge.foreground", None, "activityBarBadge.background"),
    ("textLink.foreground", None, "editorHoverWidget.background"),
    ("textLink.activeForeground", None, "editorHoverWidget.background"),
    ("notificationLink.foreground", None, "notifications.background"),
    ("input.foreground", None, "input.background"),
    ("dropdown.foreground", None, "settings.dropdownBackground"),
    (
        "editorSuggestWidget.focusHighlightForeground",
        "editorSuggestWidget.selectedBackground",
        "editorSuggestWidget.background",
    ),
    ("list.focusHighlightForeground", "quickInputList.focusBackground", "quickInput.background"),
    ("list.highlightForeground", "list.activeSelectionBackground", "sideBar.background"),
    ("list.focusHighlightForeground", "list.focusBackground", "sideBar.background"),
    ("debugView.exceptionLabelForeground", "debugView.exceptionLabelBackground", "sideBar.background"),
    ("debugView.stateLabelForeground", "debugView.stateLabelBackground", "sideBar.background"),
    ("chat.linesAddedForeground", None, "sideBar.background"),
    ("chat.linesRemovedForeground", None, "sideBar.background"),
    ("chat.slashCommandForeground", "chat.slashCommandBackground", "sideBar.background"),
    ("inputValidation.errorForeground", None, "inputValidation.errorBackground"),
    ("inputValidation.warningForeground", None, "inputValidation.warningBackground"),
    ("inputValidation.infoForeground", None, "inputValidation.infoBackground"),
    ("list.errorForeground", "list.activeSelectionBackground", "sideBar.background"),
    ("list.warningForeground", "list.activeSelectionBackground", "sideBar.background"),
    ("list.errorForeground", "list.focusBackground", "sideBar.background"),
    ("list.warningForeground", "list.focusBackground", "sideBar.background"),
    ("git.blame.editorDecorationForeground", None, "editor.background"),
    ("editorCursor.background", None, "editorCursor.foreground"),
    ("editorMultiCursor.secondary.background", None, "editorMultiCursor.secondary.foreground"),
    ("statusBar.foreground", None, "statusBar.background"),
    ("statusBar.noFolderForeground", None, "statusBar.noFolderBackground"),
    ("statusBar.debuggingForeground", None, "statusBar.debuggingBackground"),
    ("statusBarItem.offlineForeground", None, "statusBarItem.offlineBackground"),
    ("statusBarItem.offlineHoverForeground", None, "statusBarItem.offlineHoverBackground"),
    ("statusBarItem.errorHoverForeground", None, "statusBarItem.errorHoverBackground"),
    ("statusBarItem.warningHoverForeground", None, "statusBarItem.warningHoverBackground"),
    ("commandCenter.foreground", "commandCenter.debuggingBackground", "titleBar.activeBackground"),
    ("commandCenter.inactiveForeground", "commandCenter.debuggingBackground", "titleBar.inactiveBackground"),
)
_TEXT_CONTRAST_MIN = 4.5


def test_emitted_ui_labels_and_highlights_have_readable_contrast(variant_theme_output: ThemeDocument) -> None:
    colors = variant_theme_output["colors"]

    for foreground, overlay, surface in _CONTRAST_PAIRS:
        background = TCol(colors[surface])
        if overlay is not None:
            background = TCol(colors[overlay]).over(background)
        ratio = TCol(colors[foreground]).over(background).contrast(background)
        assert ratio >= _TEXT_CONTRAST_MIN, f"{foreground} on {overlay or surface}: {ratio:.2f}"


def test_status_item_contrast_on_each_bar(variant_theme_output: ThemeDocument) -> None:
    colors = variant_theme_output["colors"]
    emitted = {key: TCol(value) for key, value in colors.items() if key.startswith("statusBar")}
    for bar in ("statusBar.background", "statusBar.noFolderBackground", "statusBar.debuggingBackground"):
        backing = emitted[bar]
        for kind in ("remote", "prominent"):
            prefix = f"statusBarItem.{kind}"
            resting = emitted[f"{prefix}Background"].over(backing)
            hover = emitted[f"{prefix}HoverBackground"].over(resting)
            assert emitted[f"{prefix}Foreground"].contrast(resting) >= _TEXT_CONTRAST_MIN, (bar, kind)
            assert emitted[f"{prefix}HoverForeground"].contrast(hover) >= _TEXT_CONTRAST_MIN, (bar, kind)
        for state in ("hover", "active", "compactHover"):
            surface = emitted[f"statusBarItem.{state}Background"].over(backing)
            assert emitted["statusBarItem.hoverForeground"].contrast(surface) >= _TEXT_CONTRAST_MIN, (bar, state)


def test_error_and_warning_status_items_change_color_on_hover(variant_theme_output: ThemeDocument) -> None:
    colors = variant_theme_output["colors"]
    for kind in ("error", "warning"):
        prefix = f"statusBarItem.{kind}"
        foreground = TCol(colors[f"{prefix}Foreground"])
        resting = foreground.rendered_contrast(TCol(colors[f"{prefix}Background"]))
        hover = foreground.rendered_contrast(TCol(colors[f"{prefix}HoverBackground"]))
        assert hover > resting >= _TEXT_CONTRAST_MIN, kind


def test_command_center_debugging_background_requires_transparency(variant_theme_output: ThemeDocument) -> None:
    colors = variant_theme_output["colors"]
    # VS Code registers this color with needsTransparency enabled.
    assert TCol(colors["commandCenter.debuggingBackground"]).a < 1.0


def test_dark_primary_button_fill_has_subdued_sidebar_contrast(dark_theme_output: ThemeDocument) -> None:
    colors = dark_theme_output["colors"]
    sidebar = TCol(colors["sideBar.background"])
    resting = TCol(colors["button.background"]).rendered_contrast(sidebar)
    hover = TCol(colors["button.hoverBackground"]).rendered_contrast(sidebar)
    contrast_ceiling = 6.0
    assert resting < hover <= contrast_ceiling


@pytest.mark.parametrize(
    ("divider", "backing"),
    [("pickerGroup.border", "quickInput.background"), ("menu.separatorBackground", "menu.background")],
)
def test_dark_popup_separator_is_visible(divider: str, backing: str, dark_theme_output: ThemeDocument) -> None:
    colors = dark_theme_output["colors"]
    border = TCol(colors[divider])
    surface = TCol(colors[backing])
    contrast_floor = 1.35
    assert border.rendered_contrast(surface) >= contrast_floor


def test_floating_surfaces_and_small_navigation_markers(variant_theme_output: ThemeDocument) -> None:
    colors = {key: TCol(value) for key, value in variant_theme_output["colors"].items()}
    for key in (
        "inputValidation.errorBackground",
        "inputValidation.warningBackground",
        "inputValidation.infoBackground",
        "debugExceptionWidget.background",
        "testing.peekHeaderBackground",
        "testing.messagePeekHeaderBackground",
        "editorMarkerNavigationError.headerBackground",
        "editorMarkerNavigationWarning.headerBackground",
        "editorMarkerNavigationInfo.headerBackground",
    ):
        assert colors[key].a == 1.0, key
    for key, background in (
        ("editorOverviewRuler.wordHighlightForeground", "editorOverviewRuler.background"),
        ("editorOverviewRuler.wordHighlightStrongForeground", "editorOverviewRuler.background"),
        ("editorOverviewRuler.wordHighlightTextForeground", "editorOverviewRuler.background"),
        ("editorOverviewRuler.selectionHighlightForeground", "editorOverviewRuler.background"),
        ("editorOverviewRuler.rangeHighlightForeground", "editorOverviewRuler.background"),
        ("minimap.selectionHighlight", "minimap.background"),
        ("minimap.selectionOccurrenceHighlight", "minimap.background"),
        ("button.secondaryBorder", "button.secondaryBackground"),
        ("button.secondaryBorder", "button.secondaryHoverBackground"),
    ):
        assert colors[key].over(colors[background]).contrast(colors[background]) >= 3.0, key  # noqa: PLR2004


def test_readme_syntax_swatches_match_both_variants(theme_variant: Theme) -> None:
    readme = (Path(__file__).resolve().parents[2] / "README.md").read_text(encoding="utf-8")
    syntax = theme_variant.syntax
    for role, color in {
        "Functions": syntax.function,
        "Types / Classes": syntax.type,
        "Keywords": syntax.keyword,
        "Fields / Properties": syntax.field,
        "Strings": syntax.string,
        "Numbers": syntax.number,
        "Comments": syntax.comment,
        "Metadata / Annotations": syntax.metadata,
    }.items():
        (row,) = (line for line in readme.splitlines() if line.startswith(f"| {role} | !["))
        hexval = color.hex.removeprefix("#")
        cell = row.split("|")[3 if theme_variant.is_dark else 2].strip()
        assert cell == f"![{color.hex}](https://placehold.co/15x15/{hexval}/{hexval}.png) `{color.hex}`", role
