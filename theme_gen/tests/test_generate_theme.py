"""Structural validation test -- verifies the full generation pipeline produces valid output."""

import json
import re
from typing import cast

from theme_gen.palette.theme import Theme
from theme_gen.pipeline import ThemeDocument

HEX_RE = re.compile(r"^#[0-9A-Fa-f]{6}([0-9A-Fa-f]{2})?$")
OPAQUE_HEX_RE = re.compile(r"^#[0-9A-Fa-f]{6}$")


_COLOR_COUNT_MIN = 200
_TOKEN_COLOR_COUNT_MIN = 70
_SEMANTIC_TOKEN_COUNT_MIN = 55


class TestThemeStructure:
    def test_has_required_top_level_keys(self, variant_theme_output: ThemeDocument) -> None:
        for key in [
            "$schema",
            "name",
            "type",
            "semanticHighlighting",
            "colors",
            "tokenColors",
            "semanticTokenColors",
        ]:
            assert key in variant_theme_output, f"Missing top-level key: {key}"

    def test_schema_value(self, variant_theme_output: ThemeDocument) -> None:
        assert variant_theme_output["$schema"] == "vscode://schemas/color-theme"

    def test_type_matches_variant(self, theme_variant: Theme, variant_theme_output: ThemeDocument) -> None:
        assert variant_theme_output["type"] == ("dark" if theme_variant.is_dark else "light")

    def test_semantic_highlighting_enabled(self, variant_theme_output: ThemeDocument) -> None:
        assert variant_theme_output["semanticHighlighting"] is True

    def test_colors_are_hex_strings(self, variant_theme_output: ThemeDocument) -> None:
        colors = variant_theme_output["colors"]
        for key, val in colors.items():
            assert HEX_RE.fullmatch(val), f"colors[{key}]: invalid hex '{val}'"

    def test_token_colors_structure(self, variant_theme_output: ThemeDocument) -> None:
        token_colors = variant_theme_output["tokenColors"]
        for entry in token_colors:
            assert "name" in entry
            assert "scope" in entry
            assert "settings" in entry
            settings = cast("dict[str, str]", entry["settings"])
            for k in settings:
                assert k in ("foreground", "fontStyle")

    def test_semantic_token_values(self, variant_theme_output: ThemeDocument) -> None:
        sem = variant_theme_output["semanticTokenColors"]
        for key, val in sem.items():
            if isinstance(val, str):
                assert OPAQUE_HEX_RE.fullmatch(val), f"semantic[{key}]: invalid opaque hex"
            else:
                assert val, f"semantic[{key}]: empty style"
                if "foreground" in val:
                    assert OPAQUE_HEX_RE.fullmatch(val["foreground"]), f"semantic[{key}]: invalid opaque foreground"
                if "strikethrough" in val:
                    assert isinstance(val["strikethrough"], bool), f"semantic[{key}]: invalid flag"

    def test_json_serializable(self, theme_variant: Theme, variant_theme_output: ThemeDocument) -> None:
        text = json.dumps(variant_theme_output, indent=2)
        parsed = cast("dict[str, object]", json.loads(text))
        assert parsed["name"] == ("Rider Light Minimal Dark" if theme_variant.is_dark else "Rider Light Minimal")

    def test_color_count_in_range(self, variant_theme_output: ThemeDocument) -> None:
        count = len(variant_theme_output["colors"])
        assert count >= _COLOR_COUNT_MIN, f"Only {count} workbench colors"

    def test_token_color_count(self, variant_theme_output: ThemeDocument) -> None:
        count = len(variant_theme_output["tokenColors"])
        assert count >= _TOKEN_COLOR_COUNT_MIN, f"Only {count} tokenColors"

    def test_semantic_token_count(self, variant_theme_output: ThemeDocument) -> None:
        count = len(variant_theme_output["semanticTokenColors"])
        assert count >= _SEMANTIC_TOKEN_COUNT_MIN, f"Only {count} semanticTokenColors"
