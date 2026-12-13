"""Tests for TCol and FontStyle."""

from typing import ClassVar

import pytest
from coloraide import Color
from coloraide.everything import ColorAll

from theme_gen.core.font_style import FontStyle
from theme_gen.core.hue_series import hue_series
from theme_gen.core.tcol import TCol


@pytest.mark.parametrize("lightness", [-0.2, 1.2])
def test_color_input_rejects_extended_lightness(lightness: float) -> None:
    with pytest.raises(ValueError, match="lightness"):
        _ = TCol(Color("oklch", [lightness, 0.1, 120]))


def test_endpoint_roundoff_is_normalized_on_a_private_copy() -> None:
    source = Color("oklch", [1.0 + 2.0**-52, 0.0, 0.0])
    result = TCol(source)
    assert source.get("lightness") > 1.0
    assert result.lightness == result.color.get("lightness") == 1.0


@pytest.mark.parametrize(("hue", "wrapped"), [(-90.0, 270.0), (450.0, 90.0), (360.0, 0.0), (-1e-20, 0.0)])
@pytest.mark.parametrize("chroma", [0.0, 0.12], ids=["neutral", "chromatic"])
def test_hue_normalization_preserves_explicit_seed_and_copies_input(hue: float, wrapped: float, chroma: float) -> None:
    source = Color("oklch", [0.55, chroma, hue])
    direct = TCol(source)
    factory = TCol.from_oklch(0.55, chroma, hue)
    assert source.get("hue") == hue
    assert direct.h == direct.color.get("hue") == factory.h == wrapped
    assert direct.with_chroma(0.1).h == wrapped


def test_undefined_neutral_hue_is_exposed_as_zero() -> None:
    assert TCol.from_hex("#808080").h == 0.0


class TestTColHexRoundTrip:
    def test_opaque_hex_round_trip(self) -> None:
        t = TCol.from_hex("#FF0000")
        assert t.hex == "#FF0000"

    def test_alpha_hex_round_trip(self) -> None:
        t = TCol.from_hex("#FF000080")
        assert t.hex == "#FF000080"

    def test_white(self) -> None:
        assert TCol.from_hex("#FFFFFF").hex == "#FFFFFF"

    def test_black(self) -> None:
        assert TCol.from_hex("#000000").hex == "#000000"

    def test_lowercase_input(self) -> None:
        t = TCol.from_hex("#aabbcc")
        assert t.hex == "#AABBCC"


_HEX_8_LEN = 9
_HEX_6_LEN = 7
_ALPHA_TOLERANCE = 0.01
_BLACK_WHITE_CONTRAST_MIN = 15.0


class TestTColAlpha:
    def test_with_alpha_produces_8_digit_hex(self) -> None:
        t = TCol.from_hex("#FF0000").with_alpha(0.5)
        assert len(t.hex) == _HEX_8_LEN
        assert t.hex.endswith("80")

    def test_alpha_tie_rounds_to_even(self) -> None:
        assert TCol.from_hex("#FF0000").with_alpha(0.30).hex == "#FF00004C"

    @pytest.mark.parametrize("alpha", [1.0, 0.999])
    def test_alpha_that_rounds_to_opaque_produces_6_digit_hex(self, alpha: float) -> None:
        t = TCol.from_hex("#FF000080").with_alpha(alpha)
        assert len(t.hex) == _HEX_6_LEN

    def test_alpha_property(self) -> None:
        t = TCol.from_hex("#FF000080")
        assert abs(t.a - 0.502) < _ALPHA_TOLERANCE

    def test_invalid_alpha_raises(self) -> None:
        t = TCol.from_hex("#FF0000")
        with pytest.raises(ValueError, match="alpha must be"):
            _ = t.with_alpha(1.5)


class TestTColContrast:
    def test_color_subclasses_cannot_change_theme_metrics(self) -> None:
        class CustomDefaults(ColorAll):
            FIT: ClassVar[str] = "clip"
            CONTRAST: ClassVar[str] = "lstar"

        coords = [0.65, 0.39, 25.0]
        color = TCol(CustomDefaults("oklch", coords))
        default = TCol(Color("oklch", coords))
        white = TCol("#FFFFFF")
        assert color.hex == default.hex
        assert color.contrast(white) == pytest.approx(default.contrast(white))

    def test_out_of_gamut_contrast_uses_fitted_srgb(self) -> None:
        color = TCol.from_oklch(0.55, 0.30, 145.0)
        white = TCol("#FFFFFF")
        rendered = TCol(color.hex)
        assert color.contrast(white) == pytest.approx(rendered.contrast(white), abs=0.02)

    def test_minimum_contrast_preserves_alpha(self) -> None:
        white = TCol("#FFFFFF")
        color = TCol("#DDDDDDCC")
        floor = 4.5
        adjusted = color.with_min_contrast(white, floor)
        assert adjusted.a == color.a
        assert adjusted.rendered_contrast(white) >= floor
        assert adjusted.rendered_contrast(white) < floor + 0.05

    @pytest.mark.parametrize("as_sequence", [False, True])
    def test_minimum_contrast_checks_the_emitted_hex(self, *, as_sequence: bool) -> None:
        white = TCol("#FFFFFF")
        floor = 4.5
        adjusted = TCol("#A6A6A6").with_min_contrast((white,) if as_sequence else white, floor)
        assert Color(adjusted.hex).contrast(white.hex) >= floor

    def test_multi_surface_contrast_can_try_another_direction(self) -> None:
        backgrounds = (TCol("#000000"), TCol("#757575"))
        floor = 4.5
        adjusted = TCol("#6B6B6B").with_min_contrast(backgrounds, floor)
        assert all(adjusted.rendered_contrast(bg) >= floor for bg in backgrounds)

    def test_multi_surface_contrast_can_find_an_intermediate_color(self) -> None:
        backgrounds = (TCol("#000000"), TCol("#707070"), TCol("#FFFFFF"))
        floor = 2.1
        adjusted = TCol("#6B6B6B").with_min_contrast(backgrounds, floor)
        assert all(adjusted.rendered_contrast(bg) >= floor for bg in backgrounds)

    @pytest.mark.parametrize(("background", "expected"), [("#FFFFFF", "#000000"), ("#000000", "#FFFFFF")])
    def test_minimum_contrast_accepts_the_wcag_maximum(self, background: str, expected: str) -> None:
        floor = 21.0
        adjusted = TCol("#6B6B6B").with_min_contrast(TCol(background), floor)
        assert adjusted.hex == expected
        assert adjusted.rendered_contrast(TCol(background)) == floor

    def test_unreachable_contrast_explains_the_failure(self) -> None:
        with pytest.raises(ValueError, match="cannot reach"):
            _ = TCol("#DDDDDD20").with_min_contrast(TCol("#FFFFFF"), 4.5)

    def test_black_white_contrast(self) -> None:
        black = TCol.from_hex("#000000")
        white = TCol.from_hex("#FFFFFF")
        ratio = black.contrast(white)
        assert ratio > _BLACK_WHITE_CONTRAST_MIN

    def test_same_color_contrast(self) -> None:
        c = TCol.from_hex("#808080")
        assert c.contrast(c) == pytest.approx(1.0, abs=0.1)


class TestTColLightenDarken:
    def test_lighten_increases_lightness(self) -> None:
        t = TCol.from_hex("#808080")
        lighter = t.lighten(0.1)
        assert lighter.lightness > t.lightness

    def test_darken_decreases_lightness(self) -> None:
        t = TCol.from_hex("#808080")
        darker = t.darken(0.1)
        assert darker.lightness < t.lightness

    def test_lighten_clamps_at_1(self) -> None:
        t = TCol.from_hex("#FFFFFF")
        lighter = t.lighten(0.5)
        assert lighter.lightness <= 1.0

    def test_darken_clamps_at_0(self) -> None:
        t = TCol.from_hex("#000000")
        darker = t.darken(0.5)
        assert darker.lightness >= 0.0


class TestTColShiftHue:
    def test_shift_hue_changes_hue(self) -> None:
        t = TCol.from_hex("#FF0000")
        shifted = t.shift_hue(120)
        assert abs(shifted.h - ((t.h + 120) % 360)) < 1.0

    def test_shift_hue_wraps(self) -> None:
        t = TCol.from_oklch(0.5, 0.1, 350.0)
        shifted = t.shift_hue(30)
        assert abs(shifted.h - 20.0) < 1.0

    @pytest.mark.parametrize("shift", [360.0, 1e-12])
    def test_shift_hue_returns_same_color_for_effectively_zero_rotation(self, shift: float) -> None:
        base = TCol.from_oklch(0.5, 0.1, 350.0)
        assert base.shift_hue(shift) is base


class TestTColWithChroma:
    def test_with_chroma(self) -> None:
        t = TCol.from_hex("#FF0000")
        muted = t.with_chroma(0.05)
        assert abs(muted.c - 0.05) < _ALPHA_TOLERANCE

    def test_with_chroma_zero_is_achromatic(self) -> None:
        t = TCol.from_hex("#FF0000")
        gray = t.with_chroma(0.0)
        assert gray.c == pytest.approx(0.0, abs=0.001)

    @pytest.mark.parametrize("chroma", [-0.1, float("nan")])
    def test_invalid_chroma_raises(self, chroma: float) -> None:
        t = TCol.from_hex("#FF0000")
        with pytest.raises(ValueError, match="chroma must be"):
            _ = t.with_chroma(chroma)


@pytest.mark.parametrize(
    ("lightness", "chroma", "hue", "invalid_channel"),
    [
        (-0.1, 0.1, 120.0, "lightness"),
        (1.1, 0.1, 120.0, "lightness"),
        (float("nan"), 0.1, 120.0, "lightness"),
        (0.5, -0.1, 120.0, "chroma"),
        (0.5, float("nan"), 120.0, "chroma"),
        (0.5, 0.1, float("nan"), "hue"),
    ],
)
def test_from_oklch_rejects_invalid_components(
    lightness: float, chroma: float, hue: float, invalid_channel: str
) -> None:
    with pytest.raises(ValueError, match=rf"^{invalid_channel} must be"):
        _ = TCol.from_oklch(lightness, chroma, hue)


def test_mix_interpolates_in_srgb() -> None:
    mixed = TCol("#000000").mix(TCol("#FFFFFF"), 0.25)
    assert mixed.color.convert("srgb").coords() == pytest.approx([0.25, 0.25, 0.25])


def test_mix_interpolates_fitted_endpoints() -> None:
    red = TCol.from_oklch(0.65, 0.39, 25.0)
    blue = TCol("#4C8BCC")
    assert red.mix(blue).hex == "#A55F84"
    assert red.mix(blue, -0.5) is red
    assert red.mix(blue, 1.5).hex == blue.hex


@pytest.mark.parametrize("amount", [float("nan"), float("inf")])
def test_mix_rejects_nonfinite_amount(amount: float) -> None:
    with pytest.raises(ValueError, match="amount must be finite"):
        _ = TCol("#000000").mix(TCol("#FFFFFF"), amount)


@pytest.mark.parametrize(
    ("css", "channel"),
    [
        ("oklch(none 0.1 30)", "lightness"),
        ("oklch(0.5 none 30)", "chroma"),
        ("oklch(0.5 0.1 30 / none)", "alpha"),
    ],
)
def test_constructor_rejects_undefined_color_components(css: str, channel: str) -> None:
    with pytest.raises(ValueError, match=rf"^{channel} must be"):
        _ = TCol(Color(css))


@pytest.mark.parametrize(("lightness", "hex_color"), [(0.0, "#000000"), (100.0, "#FFFFFF")])
def test_lab_endpoints_have_no_chroma(lightness: float, hex_color: str) -> None:
    assert TCol.from_lab_l(lightness, 0.15, 40.0).hex == hex_color


def test_lab_conversion_checks_inputs_and_reports_unreachable_target() -> None:
    with pytest.raises(ValueError, match="target_lab_l must be"):
        _ = TCol.from_lab_l(101.0, 0.15, 40.0)
    with pytest.raises(ValueError, match="cannot reach Lab L"):
        _ = TCol.from_lab_l(99.99, 0.15, 40.0)


def test_hue_series_starts_at_base_and_wraps_at_full_rotation() -> None:
    base = TCol.from_oklch(0.5, 0.1, 350.0)
    series = hue_series(base, 3)
    assert isinstance(series, tuple)
    assert series[0] is base
    assert [color.h for color in series] == pytest.approx([350.0, 14.0, 38.0])


class TestTColDefensiveCopy:
    def test_external_color_mutation_does_not_affect_tcol(self) -> None:
        c = Color("oklch", [0.5, 0.1, 262])
        t = TCol(c)
        original_hex = t.hex
        # Mutate the external Color
        _ = c.set("lightness", 0.9)
        assert t.hex == original_hex

    def test_from_oklch_is_independent(self) -> None:
        t1 = TCol.from_oklch(0.5, 0.1, 262)
        t2 = t1.lighten(0.2)
        assert t1.hex != t2.hex
        assert t1.lightness < t2.lightness


class TestTColEquality:
    def test_same_hex_equal(self) -> None:
        assert TCol.from_hex("#FF0000") == TCol.from_hex("#FF0000")

    def test_different_hex_not_equal(self) -> None:
        assert TCol.from_hex("#FF0000") != TCol.from_hex("#00FF00")

    def test_hashable(self) -> None:
        s = {TCol.from_hex("#FF0000"), TCol.from_hex("#FF0000")}
        assert len(s) == 1


class TestFontStyle:
    def test_values(self) -> None:
        assert FontStyle.ITALIC.value == "italic"
        assert FontStyle.BOLD.value == "bold"
        assert FontStyle.NONE.value == ""

    def test_is_str(self) -> None:
        assert isinstance(FontStyle.ITALIC, str)
