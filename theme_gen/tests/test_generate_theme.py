"""Structural validation test -- verifies the full generation pipeline produces valid output."""

import json
import re
from typing import cast

import pytest

from theme_gen.lang.protocol import SemanticTokenColors

HEX_RE = re.compile(r"^#[0-9A-Fa-f]{6}([0-9A-Fa-f]{2})?$")
OPAQUE_HEX_RE = re.compile(r"^#[0-9A-Fa-f]{6}$")


_COLOR_COUNT_MIN = 200
_TOKEN_COLOR_COUNT_MIN = 70
_SEMANTIC_TOKEN_COUNT_MIN = 55


@pytest.fixture(params=["light", "dark"])
def generated_variant(
    request: pytest.FixtureRequest, theme_output: dict[str, object], dark_theme_output: dict[str, object]
) -> tuple[str, dict[str, object]]:
    variant = cast("str", request.param)
    return variant, dark_theme_output if variant == "dark" else theme_output


class TestThemeStructure:
    @pytest.fixture
    def output(self, generated_variant: tuple[str, dict[str, object]]) -> dict[str, object]:
        return generated_variant[1]

    def test_has_required_top_level_keys(self, output: dict[str, object]) -> None:
        for key in [
            "$schema",
            "name",
            "type",
            "semanticHighlighting",
            "colors",
            "tokenColors",
            "semanticTokenColors",
        ]:
            assert key in output, f"Missing top-level key: {key}"

    def test_schema_value(self, output: dict[str, object]) -> None:
        assert output["$schema"] == "vscode://schemas/color-theme"

    def test_type_matches_variant(self, generated_variant: tuple[str, dict[str, object]]) -> None:
        variant, output = generated_variant
        assert output["type"] == variant

    def test_semantic_highlighting_enabled(self, output: dict[str, object]) -> None:
        assert output["semanticHighlighting"] is True

    def test_colors_are_hex_strings(self, output: dict[str, object]) -> None:
        colors = cast("dict[str, str]", output["colors"])
        for key, val in colors.items():
            assert HEX_RE.match(val), f"colors[{key}]: invalid hex '{val}'"

    def test_token_colors_structure(self, output: dict[str, object]) -> None:
        token_colors = cast("list[dict[str, object]]", output["tokenColors"])
        for entry in token_colors:
            assert "name" in entry
            assert "scope" in entry
            assert "settings" in entry
            settings = cast("dict[str, str]", entry["settings"])
            for k in settings:
                assert k in ("foreground", "fontStyle")

    def test_semantic_token_values(self, output: dict[str, object]) -> None:
        sem = cast("SemanticTokenColors", output["semanticTokenColors"])
        for key, val in sem.items():
            if isinstance(val, str):
                assert OPAQUE_HEX_RE.fullmatch(val), f"semantic[{key}]: invalid opaque hex"
            else:
                assert val, f"semantic[{key}]: empty style"
                if "foreground" in val:
                    assert OPAQUE_HEX_RE.fullmatch(val["foreground"]), f"semantic[{key}]: invalid opaque foreground"
                if "strikethrough" in val:
                    assert isinstance(val["strikethrough"], bool), f"semantic[{key}]: invalid flag"

    def test_json_serializable(self, generated_variant: tuple[str, dict[str, object]]) -> None:
        variant, output = generated_variant
        text = json.dumps(output, indent=2)
        parsed = cast("dict[str, object]", json.loads(text))
        assert parsed["name"] == ("Rider Light Minimal Dark" if variant == "dark" else "Rider Light Minimal")

    def test_color_count_in_range(self, output: dict[str, object]) -> None:
        colors = cast("dict[str, str]", output["colors"])
        count = len(colors)
        assert count >= _COLOR_COUNT_MIN, f"Only {count} workbench colors"

    def test_token_color_count(self, output: dict[str, object]) -> None:
        token_colors = cast("list[dict[str, object]]", output["tokenColors"])
        count = len(token_colors)
        assert count >= _TOKEN_COLOR_COUNT_MIN, f"Only {count} tokenColors"

    def test_semantic_token_count(self, output: dict[str, object]) -> None:
        sem = cast("dict[str, object]", output["semanticTokenColors"])
        count = len(sem)
        assert count >= _SEMANTIC_TOKEN_COUNT_MIN, f"Only {count} semanticTokenColors"
