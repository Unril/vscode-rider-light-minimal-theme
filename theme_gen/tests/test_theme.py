"""Tests for SyntaxPalette, EditorPalette, and Theme."""

from dataclasses import fields as dc_fields
from typing import cast

import pytest
from coloraide import Color

from theme_gen.core.tcol import TCol
from theme_gen.palette.ansi import AnsiColors
from theme_gen.palette.editor import (
    EditorChrome,
    EditorPalette,
    OutputColors,
    SelectionColors,
    SymbolColors,
    WidgetColors,
)
from theme_gen.palette.palette import Palette
from theme_gen.palette.syntax import SyntaxPalette
from theme_gen.palette.theme import Theme
from theme_gen.pipeline import build_theme_document

_WCAG_AA = 4.5
_DARK_SYNTAX_CONTRAST_CEILING = 8.6
_LAB_L_TOLERANCE = 0.5  # Lab L* precision after sRGB gamut mapping and hex rounding
_FG_LIGHT_MIN = 0.7  # dark-variant foreground must be lighter than this
_HUE_WRAP = 180  # half-circle for shortest-arc hue comparison
_HUE_DRIFT_MAX = 5.0  # max acceptable hue drift between light and dark variants
_ALPHA_OPAQUE_MIN = 0.5  # colors with alpha below this are transparent overlays
_LIGHTNESS_RANGE_MIN = 0.10  # dark editor palette: minimum acceptable lightness
_LIGHTNESS_RANGE_MAX = 0.95  # dark editor palette: maximum acceptable lightness
_DARK_BG_MAX_LIGHTNESS = 0.3  # dark palette background must be darker than this
_CHROMA_TOLERANCE = 0.01  # acceptable chroma drift after darkening


class TestTColFromLabL:
    """TCol.from_lab_l: create a TCol at the OkLCh L that achieves a target CIELab L*."""

    def _actual_lab_l(self, col: TCol) -> float:
        return Color(col.hex).convert("lab-d65").get("lightness")

    def test_achieves_target_lab_l_for_blue_hue(self) -> None:
        col = TCol.from_lab_l(44.0, 0.25, 265.0)
        assert abs(self._actual_lab_l(col) - 44.0) < _LAB_L_TOLERANCE

    def test_achieves_target_lab_l_for_purple_hue(self) -> None:
        col = TCol.from_lab_l(34.0, 0.25, 310.0)
        assert abs(self._actual_lab_l(col) - 34.0) < _LAB_L_TOLERANCE

    def test_achieves_target_lab_l_for_brown_hue(self) -> None:
        col = TCol.from_lab_l(54.0, 0.08, 40.0)
        assert abs(self._actual_lab_l(col) - 54.0) < _LAB_L_TOLERANCE

    def test_returns_tcol_instance(self) -> None:
        col = TCol.from_lab_l(44.0, 0.12, 175.0)
        assert isinstance(col, TCol)

    def test_oklch_l_is_in_valid_range(self) -> None:
        col = TCol.from_lab_l(44.0, 0.12, 175.0)
        assert 0.0 <= col.lightness <= 1.0

    @pytest.mark.parametrize("hue", [40.0, 85.0, 130.0, 175.0, 220.0, 265.0, 310.0, 355.0])
    def test_all_cluster_hues_achieve_mid_tier_target(self, hue: float) -> None:
        col = TCol.from_lab_l(44.0, 0.12, hue)
        assert abs(self._actual_lab_l(col) - 44.0) < _LAB_L_TOLERANCE

    def test_higher_target_produces_higher_oklch_l(self) -> None:
        bright = TCol.from_lab_l(54.0, 0.12, 265.0)
        dark = TCol.from_lab_l(34.0, 0.12, 265.0)
        assert bright.lightness > dark.lightness

    def test_achromatic_color_achieves_target(self) -> None:
        col = TCol.from_lab_l(44.0, 0.0, 0.0)
        assert abs(self._actual_lab_l(col) - 44.0) < _LAB_L_TOLERANCE


class TestTColWithMinContrast:
    """TCol.with_min_contrast: darken a color until it meets a contrast floor."""

    _BG: TCol = TCol.from_hex("#FFFFFF")

    def test_returns_self_when_already_passes(self) -> None:
        dark = TCol.from_oklch(0.40, 0.25, 265.0)
        assert dark.contrast(self._BG) > _WCAG_AA
        result = dark.with_min_contrast(self._BG, _WCAG_AA)
        assert result == dark

    def test_darkens_to_meet_wcag_aa_floor(self) -> None:
        light = TCol.from_oklch(0.70, 0.12, 175.0)
        assert light.contrast(self._BG) < _WCAG_AA
        result = light.with_min_contrast(self._BG, _WCAG_AA)
        assert result.rendered_contrast(self._BG) >= _WCAG_AA

    def test_contrast_is_exact_not_over_darkened(self) -> None:
        light = TCol.from_oklch(0.70, 0.12, 175.0)
        result = light.with_min_contrast(self._BG, _WCAG_AA)
        assert result.rendered_contrast(self._BG) < _WCAG_AA + 0.05

    def test_preserves_hue(self) -> None:
        light = TCol.from_oklch(0.70, 0.12, 175.0)
        result = light.with_min_contrast(self._BG, _WCAG_AA)
        assert abs(result.h - 175.0) < 1.0

    def test_preserves_chroma(self) -> None:
        light = TCol.from_oklch(0.70, 0.12, 175.0)
        result = light.with_min_contrast(self._BG, _WCAG_AA)
        assert abs(result.c - 0.12) < _CHROMA_TOLERANCE

    def test_zero_floor_returns_self_unchanged(self) -> None:
        col = TCol.from_oklch(0.80, 0.12, 175.0)
        result = col.with_min_contrast(self._BG, 0.0)
        assert result == col

    def test_result_is_darker_than_input(self) -> None:
        light = TCol.from_oklch(0.70, 0.12, 175.0)
        result = light.with_min_contrast(self._BG, _WCAG_AA)
        assert result.lightness < light.lightness


class TestTColWithMinContrastDark:
    """TCol.with_min_contrast on a dark background: lightens to meet contrast floor."""

    _BG: TCol = TCol.from_oklch(0.20, 0.015, 260.0)

    def test_returns_self_when_already_passes(self) -> None:
        light = TCol.from_oklch(0.80, 0.12, 175.0)
        assert light.contrast(self._BG) > _WCAG_AA
        result = light.with_min_contrast(self._BG, _WCAG_AA)
        assert result == light

    def test_lightens_to_meet_wcag_aa_floor(self) -> None:
        dark = TCol.from_oklch(0.30, 0.12, 175.0)
        assert dark.contrast(self._BG) < _WCAG_AA
        result = dark.with_min_contrast(self._BG, _WCAG_AA)
        assert result.rendered_contrast(self._BG) >= _WCAG_AA

    def test_contrast_is_exact_not_over_lightened(self) -> None:
        dark = TCol.from_oklch(0.30, 0.12, 175.0)
        result = dark.with_min_contrast(self._BG, _WCAG_AA)
        assert result.rendered_contrast(self._BG) < _WCAG_AA + 0.05

    def test_preserves_hue(self) -> None:
        dark = TCol.from_oklch(0.30, 0.12, 175.0)
        result = dark.with_min_contrast(self._BG, _WCAG_AA)
        assert abs(result.h - 175.0) < 1.0

    def test_preserves_chroma(self) -> None:
        dark = TCol.from_oklch(0.30, 0.12, 175.0)
        result = dark.with_min_contrast(self._BG, _WCAG_AA)
        assert abs(result.c - 0.12) < _CHROMA_TOLERANCE

    def test_result_is_lighter_than_input(self) -> None:
        dark = TCol.from_oklch(0.30, 0.12, 175.0)
        result = dark.with_min_contrast(self._BG, _WCAG_AA)
        assert result.lightness > dark.lightness

    def test_zero_floor_returns_self_unchanged(self) -> None:
        col = TCol.from_oklch(0.30, 0.12, 175.0)
        result = col.with_min_contrast(self._BG, 0.0)
        assert result == col


class TestSyntaxPalette:
    @pytest.mark.parametrize("is_dark", [False, True], ids=["light", "dark"])
    def test_zero_chroma_creates_neutral_syntax_and_quotes(self, *, is_dark: bool) -> None:
        background = TCol("#1F1A11" if is_dark else "#FFFFFF")
        syntax = SyntaxPalette.create(background=background, is_dark=is_dark, chroma_scale=0.0)
        assert syntax.keyword.c == 0.0
        assert all(color.c == 0.0 for color in syntax.editor_depth_colors)
        assert all(color.c == 0.0 for color in syntax.hue_shifted_quote)

    def test_create_produces_all_roles(self) -> None:
        bg = TCol.from_hex("#FFFFFF")
        sp = SyntaxPalette.create(background=bg)
        roles = [
            "keyword",
            "control",
            "type",
            "function",
            "string",
            "number",
            "comment",
            "function_decl",
            "namespace",
            "field",
            "field_const",
            "escape",
            "metadata",
            "enum_member",
            "param",
            "punct",
            "deprecated",
        ]
        for role in roles:
            assert isinstance(getattr(sp, role), TCol)

    def test_foreground_and_background(self) -> None:
        bg = TCol.from_hex("#FFFFFF")
        sp = SyntaxPalette.create(background=bg)
        assert sp.background.hex == "#FFFFFF"
        assert sp.foreground.hex == "#000000"


class TestSyntaxPaletteDark:
    _DARK_BG: TCol = TCol.from_oklch(0.25, 0.018, 82.0)

    def test_create_produces_all_roles(self) -> None:
        sp = SyntaxPalette.create(background=self._DARK_BG, is_dark=True)
        roles = [
            "keyword",
            "control",
            "type",
            "function",
            "string",
            "number",
            "comment",
            "function_decl",
            "namespace",
            "field",
            "field_const",
            "escape",
            "metadata",
            "enum_member",
            "param",
            "punct",
            "deprecated",
        ]
        for role in roles:
            assert isinstance(getattr(sp, role), TCol)

    def test_foreground_is_light(self) -> None:
        sp = SyntaxPalette.create(background=self._DARK_BG, is_dark=True)
        assert sp.foreground.lightness > _FG_LIGHT_MIN

    def test_same_hues_as_light(self) -> None:
        light_sp = SyntaxPalette.create(background=TCol.from_hex("#FFFFFF"))
        dark_sp = SyntaxPalette.create(background=self._DARK_BG, is_dark=True)
        for role in ["keyword", "type", "function", "string", "number", "comment", "field", "metadata"]:
            light_col = cast("TCol", getattr(light_sp, role))
            dark_col = cast("TCol", getattr(dark_sp, role))
            diff = abs(light_col.h - dark_col.h) % 360
            if diff > _HUE_WRAP:
                diff = 360 - diff
            assert diff < _HUE_DRIFT_MAX, f"{role} hue drift: light={light_col.h:.1f} dark={dark_col.h:.1f}"


class TestEditorPalette:
    def test_create_produces_all_fields(self) -> None:
        bg = TCol.from_hex("#FFFFFF")
        sp = SyntaxPalette.create(background=bg)
        p = Palette.for_light()
        ep = EditorPalette.create(sp, p)
        assert isinstance(ep.chrome.caret, TCol)
        assert isinstance(ep.selection.primary, TCol)
        assert isinstance(ep.symbols.cls, TCol)
        assert isinstance(ep.output.error, TCol)

    def test_symbol_colors_from_syntax(self) -> None:
        bg = TCol.from_hex("#FFFFFF")
        sp = SyntaxPalette.create(background=bg)
        p = Palette.for_light()
        ep = EditorPalette.create(sp, p)
        assert ep.symbols.cls == sp.type
        assert ep.symbols.function == sp.function


class TestEditorPaletteDark:
    def test_create_produces_all_fields(self) -> None:
        t = Theme.create(is_dark=True)
        ep = t.editor
        assert isinstance(ep.chrome.caret, TCol)
        assert isinstance(ep.selection.primary, TCol)
        assert isinstance(ep.symbols.cls, TCol)
        assert isinstance(ep.output.error, TCol)

    def test_all_opaque_colors_in_lightness_range(self) -> None:
        t = Theme.create(is_dark=True)
        ep = t.editor
        sub_palettes: list[
            tuple[str, SymbolColors | OutputColors | EditorChrome | SelectionColors | WidgetColors | AnsiColors]
        ] = [
            ("symbols", ep.symbols),
            ("output", ep.output),
            ("chrome", ep.chrome),
            ("selection", ep.selection),
            ("widgets", ep.widgets),
            ("ansi", ep.ansi),
        ]
        for sub_name, sub in sub_palettes:
            for f in dc_fields(sub):
                col = cast("TCol", getattr(sub, f.name))
                if col.a < _ALPHA_OPAQUE_MIN:
                    continue
                assert _LIGHTNESS_RANGE_MIN <= col.lightness <= _LIGHTNESS_RANGE_MAX, (
                    f"{sub_name}.{f.name}: L={col.lightness:.3f} out of range"
                )


class TestAnsiColors:
    def test_neutral_ramp_is_ordered_in_both_variants(self) -> None:
        for is_dark in (False, True):
            ansi = Theme.create(is_dark=is_dark).editor.ansi
            assert ansi.bright_white.lightness > ansi.white.lightness > ansi.bright_black.lightness

    def test_black_sits_on_the_variant_side_of_the_terminal_background(self) -> None:
        light, dark = Theme.create(is_dark=False), Theme.create(is_dark=True)
        assert light.editor.ansi.black.lightness < light.palette.background.lightness
        # Dark: ANSI black must sit ABOVE the terminal background or dim CLI output vanishes.
        assert dark.editor.ansi.black.lightness > dark.palette.background.lightness


class TestTheme:
    def test_create_produces_valid_theme(self) -> None:
        t = Theme.create()
        assert isinstance(t.palette, Palette)
        assert isinstance(t.syntax, SyntaxPalette)
        assert isinstance(t.editor, EditorPalette)
        assert t.is_dark is False

    def test_create_dark_produces_valid_theme(self) -> None:
        t = Theme.create(is_dark=True)
        assert isinstance(t.palette, Palette)
        assert isinstance(t.syntax, SyntaxPalette)
        assert isinstance(t.editor, EditorPalette)
        assert t.is_dark is True

    def test_dark_palette_background_is_dark(self) -> None:
        t = Theme.create(is_dark=True)
        assert t.palette.background.lightness < _DARK_BG_MAX_LIGHTNESS

    @pytest.mark.parametrize("is_dark", [False, True], ids=["light", "dark"])
    def test_emitted_syntax_colors_pass_wcag_aa(self, *, is_dark: bool) -> None:
        syntax = Theme.create(is_dark=is_dark).syntax
        background = Color(syntax.background.hex)
        for field in dc_fields(syntax):
            value = cast("object", getattr(syntax, field.name))
            if isinstance(value, TCol) and field.name != "background":
                assert Color(value.hex).contrast(background) >= _WCAG_AA, field.name
        for color in syntax.hue_shifted:
            assert Color(color.hex).contrast(background) >= _WCAG_AA, color.hex

    def test_dark_syntax_and_bracket_pairs_stay_below_contrast_ceiling(self) -> None:
        document = build_theme_document(is_dark=True)
        colors = document["colors"]
        background = TCol(colors["editor.background"])
        editor_foreground = colors["editor.foreground"]
        token_foregrounds = [
            (f"TextMate {rule['name']}", cast("dict[str, str]", rule["settings"]).get("foreground"))
            for rule in document["tokenColors"]
        ]
        token_foregrounds.extend(
            (f"semantic {scope}", style if isinstance(style, str) else style.get("foreground"))
            for scope, style in document["semanticTokenColors"].items()
        )
        plain_roles = {
            "semantic label",
            "semantic preprocessorText:csharp",
            "TextMate Labels",
            "TextMate Constant placeholder",
            "TextMate Reset embedded expression colors",
            "TextMate CSS property values",
            "TextMate Markdown body text",
            "TextMate Markdown fenced code body",
        }
        foregrounds = [
            (name, fg)
            for name, fg in token_foregrounds
            if fg is not None and (name not in plain_roles or fg != editor_foreground)
        ]
        foregrounds.extend(
            (key, fg) for key, fg in colors.items() if key.startswith("editorBracketHighlight.foreground")
        )
        for name, fg in foregrounds:
            ratio = TCol(fg).rendered_contrast(background)
            assert ratio <= _DARK_SYNTAX_CONTRAST_CEILING, f"{name} ({fg}) on editor.background: {ratio:.2f}"

    @pytest.mark.parametrize("is_dark", [False, True], ids=["light", "dark"])
    def test_syntax_stays_readable_on_editor_highlights(self, *, is_dark: bool) -> None:
        syntax = Theme.create(is_dark=is_dark).syntax
        syntax_colors = [
            (field.name, TCol(value.hex))
            for field in dc_fields(syntax)
            if field.name != "background" and isinstance(value := cast("object", getattr(syntax, field.name)), TCol)
        ]
        document = build_theme_document(is_dark=is_dark)
        for rule in document["tokenColors"]:
            name = cast("str", rule["name"])
            if name.startswith(("Markdown H", "Markdown heading ", "Invalid ")) or name == "Markup deleted":
                settings = cast("dict[str, str]", rule["settings"])
                syntax_colors.append((name, TCol(settings["foreground"])))
        colors = {key: TCol(value) for key, value in document["colors"].items()}
        syntax_colors.extend(
            (key, color) for key, color in colors.items() if key.startswith("editorBracketHighlight.foreground")
        )
        editor = colors["editor.background"]
        for key in (
            "editor.selectionBackground",
            "editor.inactiveSelectionBackground",
            "editor.selectionHighlightBackground",
            "editor.hoverHighlightBackground",
            "editor.wordHighlightBackground",
            "editor.wordHighlightStrongBackground",
            "editorBracketMatch.background",
            "editor.stackFrameHighlightBackground",
            "editor.focusedStackFrameHighlightBackground",
            "editor.findMatchBackground",
            "editor.findMatchHighlightBackground",
            "diffEditor.insertedTextBackground",
            "diffEditor.removedTextBackground",
        ):
            backing = colors[key.replace("Text", "Line")].over(editor) if key.startswith("diffEditor.") else editor
            surface = colors[key].over(backing)
            for role, color in syntax_colors:
                ratio = color.contrast(surface)
                assert ratio >= _WCAG_AA, f"{role} on {key}: {ratio:.2f}"

    @pytest.mark.parametrize("is_dark", [False, True], ids=["light", "dark"])
    def test_editor_selection_and_find_fills_increase_in_strength(self, *, is_dark: bool) -> None:
        colors = {key: TCol(value) for key, value in build_theme_document(is_dark=is_dark)["colors"].items()}
        editor = colors["editor.background"]
        keys = (
            "editor.hoverHighlightBackground",
            "editor.inactiveSelectionBackground",
            "editor.selectionHighlightBackground",
            "editor.findMatchBackground",
            "editor.selectionBackground",
        )
        contrasts = [colors[key].over(editor).contrast(editor) for key in keys]
        assert contrasts == sorted(set(contrasts))

    @pytest.mark.parametrize("is_dark", [False, True], ids=["light", "dark"])
    def test_emitted_chromatic_ansi_colors_pass_wcag_aa(self, *, is_dark: bool) -> None:
        theme = Theme.create(is_dark=is_dark)
        colors = theme.editor.ansi
        background = Color(theme.palette.background.hex)
        for field in dc_fields(colors):
            # The neutral slots intentionally preserve a terminal black-to-white ramp.
            if not field.name.endswith(("black", "white")):
                color = cast("TCol", getattr(colors, field.name))
                assert Color(color.hex).contrast(background) >= _WCAG_AA, field.name
