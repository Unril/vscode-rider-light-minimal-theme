"""TCol -- immutable OKLCH color wrapper for theme generation.

Wraps coloraide.Color in OKLCH space. Color operations leave the original instance unchanged. Hex output uses perceptual gamut mapping to sRGB.
"""

import math
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import Self, override

from coloraide import Color
from scipy.optimize import brentq

_OKLCH = "oklch"
_SRGB = "srgb"
_CH_L = "lightness"
_CH_C = "chroma"
_CH_H = "hue"
_FULL_HUE_ROTATION = 360.0
_MAX_CHANNEL = 255
_LAB_D65 = "lab-d65"
_LAB_MAX_LIGHTNESS = 100.0
_SRGB_FIT_METHOD = "raytrace"
_CONTRAST_METHOD = "wcag21"
_MAX_WCAG_CONTRAST = 21.0
_LIGHTNESS_SEARCH_TOLERANCE = 1e-7
MIDPOINT_LIGHTNESS = 0.5

# Ramp from the APCA generator's even-chroma mode. Each step sets lightness and scales seed chroma.
_SHADE_STEPS = {
    100: (0.95, 0.10),
    200: (0.88, 0.27),
    300: (0.80, 0.48),
    400: (0.72, 0.71),
    500: (0.64, 1.00),
    600: (0.56, 0.89),
    700: (0.48, 0.75),
    800: (0.38, 0.60),
    900: (0.28, 0.43),
}


def _validate_chroma_and_hue(chroma: float, hue: float) -> None:
    if not math.isfinite(chroma) or chroma < 0.0:
        raise ValueError(f"chroma must be finite and >= 0.0, got {chroma}")
    if not math.isfinite(hue):
        raise ValueError(f"hue must be finite, got {hue}")


def _build_hex(srgb: Color) -> str:
    """Uppercase hex from a gamut-fitted sRGB Color."""
    # Keep half-even rounding and omit alpha if it rounds to opaque.
    channels = bytes(round(value * _MAX_CHANNEL) for value in srgb[:])
    if channels[-1] == _MAX_CHANNEL:
        channels = channels[:3]
    return "#" + channels.hex().upper()


def _wcag_contrast(foreground: Color, background: Color) -> float:
    ratio = foreground.contrast(background, method=_CONTRAST_METHOD)
    # ColorAide's luminance calculation can put black on white one ULP below 21.
    if math.isclose(ratio, _MAX_WCAG_CONTRAST, rel_tol=0.0, abs_tol=math.ulp(_MAX_WCAG_CONTRAST)):
        return _MAX_WCAG_CONTRAST
    return ratio


def _over_srgb(foreground: Color, background: Color) -> Color:
    if foreground.alpha() == 1.0:
        return foreground
    return Color.layer([foreground, background], space=_SRGB, out_space=_SRGB)


@dataclass(frozen=True, init=False, eq=False, repr=False)
class TCol:
    """Immutable theme color stored in OKLCH, converted to sRGB on output.

    Eagerly caches hex string and OKLCH components so repeated access is free. Defensively copies the underlying coloraide.Color on construction.
    """

    _color: Color
    _srgb: Color
    _hex: str
    _l: float
    _c: float
    _h: float
    _a: float

    def __init__(self, value: Color | str) -> None:
        color = Color("#" + value.strip().lstrip("#")) if isinstance(value, str) else value
        oklch = color.convert(_OKLCH)
        lightness, chroma, hue = oklch.coords()
        alpha = oklch.alpha()
        if not math.isfinite(lightness):
            raise ValueError(f"lightness must be finite, got {lightness}")
        if not 0.0 <= lightness <= 1.0:
            bounded = min(1.0, max(0.0, lightness))
            if abs(lightness - bounded) > math.ulp(1.0) * 4:
                raise ValueError(f"lightness must be 0.0-1.0, got {lightness}")
            lightness = bounded
            _ = oklch.set(_CH_L, bounded)
        if not 0.0 <= alpha <= 1.0:
            raise ValueError(f"alpha must be 0.0-1.0, got {alpha}")
        # Preserve a neutral seed's explicit hue for operations that add chroma later.
        if math.isnan(hue):
            hue = 0.0
        _validate_chroma_and_hue(chroma, hue)
        if not 0.0 <= hue < _FULL_HUE_ROTATION:
            hue %= _FULL_HUE_ROTATION
            # A tiny negative angle can round to 360 after taking the remainder.
            if hue == _FULL_HUE_ROTATION:
                hue = 0.0
            _ = oklch.set(_CH_H, hue)
        srgb = oklch.convert(_SRGB).fit(_SRGB, method=_SRGB_FIT_METHOD)

        object.__setattr__(self, "_color", oklch)
        object.__setattr__(self, "_srgb", srgb)
        object.__setattr__(self, "_hex", _build_hex(srgb))
        object.__setattr__(self, "_l", lightness)
        object.__setattr__(self, "_c", chroma)
        object.__setattr__(self, "_h", hue)
        object.__setattr__(self, "_a", alpha)

    @classmethod
    def from_hex(cls, hex_str: str) -> Self:
        """Create from shorthand or full sRGB hex, with optional alpha."""
        return cls(hex_str)

    @classmethod
    def from_oklch(cls, lightness: float, chroma: float, hue: float) -> Self:
        """Create from OKLCH components.

        Hue normalized to 0-360.
        """
        if not 0.0 <= lightness <= 1.0:
            raise ValueError(f"lightness must be 0.0-1.0, got {lightness}")
        _validate_chroma_and_hue(chroma, hue)
        return cls(Color(_OKLCH, [lightness, chroma, hue]))

    @property
    def hex(self) -> str:
        """#RRGGBB or #RRGGBBAA via perceptual gamut mapping."""
        return self._hex

    @property
    def lightness(self) -> float:
        """OKLCH lightness (0.0-1.0)."""
        return self._l

    @property
    def c(self) -> float:
        """OKLCH chroma (0.0+)."""
        return self._c

    @property
    def h(self) -> float:
        """OKLCH hue in [0, 360).

        0.0 when the hue is undefined.
        """
        return self._h

    @property
    def a(self) -> float:
        """Alpha (0.0-1.0)."""
        return self._a

    @property
    def color(self) -> Color:
        """Underlying OKLCH coloraide.Color (read-only clone)."""
        return self._color.clone()

    def with_alpha(self, alpha: float) -> Self:
        """New TCol with given alpha (0.0-1.0)."""
        if not 0.0 <= alpha <= 1.0:
            raise ValueError(f"alpha must be 0.0-1.0, got {alpha}")
        c = self.color
        c[-1] = alpha
        return type(self)(c)

    @property
    def a05(self) -> Self:
        """This color at 5% opacity."""
        return self.with_alpha(0.05)

    @property
    def a15(self) -> Self:
        """This color at 15% opacity."""
        return self.with_alpha(0.15)

    @property
    def a25(self) -> Self:
        """This color at 25% opacity."""
        return self.with_alpha(0.25)

    @property
    def a50(self) -> Self:
        """This color at 50% opacity."""
        return self.with_alpha(0.50)

    @property
    def a80(self) -> Self:
        """This color at 80% opacity."""
        return self.with_alpha(0.80)

    # ── Lightness steps ──

    @property
    def lighter(self) -> Self:
        """Lightness +0.15 (one step lighter)."""
        return self.lighten(0.15)

    @property
    def darker(self) -> Self:
        """Lightness -0.15 (one step darker)."""
        return self.darken(0.15)

    @property
    def much_lighter(self) -> Self:
        """Lightness +0.35 (two steps lighter)."""
        return self.lighten(0.35)

    @property
    def much_darker(self) -> Self:
        """Lightness -0.35 (two steps darker)."""
        return self.darken(0.35)

    # ── Chroma steps ──

    @property
    def muted(self) -> Self:
        """Chroma set to 0.04 (barely tinted)."""
        return self.with_chroma(0.04)

    @property
    def soft(self) -> Self:
        """Chroma set to 0.07 (gentle color)."""
        return self.with_chroma(0.07)

    @property
    def vivid(self) -> Self:
        """Chroma set to 0.15 (full saturation)."""
        return self.with_chroma(0.15)

    def shade(self, step: int) -> Self:
        """Select a ramp step from 100 to 900 in increments of 100."""
        coordinates = _SHADE_STEPS.get(step)
        if coordinates is None:
            raise ValueError(f"unknown shade step {step}, expected a multiple of 100 from 100 to 900")
        lightness, chroma_scale = coordinates
        return self._with_lightness(lightness, chroma_scale=chroma_scale)

    def _with_lightness(self, lightness: float, *, chroma_scale: float = 1.0) -> Self:
        """New TCol at target lightness with scaled chroma, preserving hue and alpha."""
        c = self.color
        _ = c.set(_CH_L, lightness)
        _ = c.set(_CH_C, self._c * chroma_scale)
        return type(self)(c)

    def lighten(self, amount: float) -> Self:
        """Increase OKLCH lightness by amount.

        Uses the magnitude of amount and clamps to 0.0-1.0.
        """
        return self._shift_lightness(abs(amount))

    def darken(self, amount: float) -> Self:
        """Decrease OKLCH lightness by amount.

        Uses the magnitude of amount and clamps to 0.0-1.0.
        """
        return self._shift_lightness(-abs(amount))

    def _shift_lightness(self, delta: float) -> Self:
        if not math.isfinite(delta):
            raise ValueError(f"amount must be finite, got {delta}")
        return self._with_lightness(min(1.0, max(0.0, self._l + delta)))

    def shift_hue(self, degrees: float) -> Self:
        """Rotate hue by degrees.

        Returns self unchanged when shift is a full rotation.
        """
        if not math.isfinite(degrees):
            raise ValueError(f"degrees must be finite, got {degrees}")
        if math.isclose(math.remainder(degrees, _FULL_HUE_ROTATION), 0.0, abs_tol=1e-9):
            return self
        c = self.color
        _ = c.set(_CH_H, (self._h + degrees) % _FULL_HUE_ROTATION)
        return type(self)(c)

    def with_chroma(self, chroma: float) -> Self:
        """New TCol with absolute chroma value."""
        if not math.isfinite(chroma) or chroma < 0.0:
            raise ValueError(f"chroma must be finite and >= 0.0, got {chroma}")
        c = self.color
        _ = c.set(_CH_C, chroma)
        return type(self)(c)

    def contrast(self, other: TCol) -> float:
        """WCAG contrast between gamut-fitted sRGB colors.

        Composite translucent colors with over() first.
        """
        return _wcag_contrast(self._srgb, other._srgb)

    def rendered_contrast(self, background: TCol) -> float:
        """WCAG contrast after hex quantization and sRGB alpha compositing."""
        return _wcag_contrast(*self._rendered_pair(background))

    def _rendered_pair(self, background: TCol) -> tuple[Color, Color]:
        bg = background._opaque_srgb(rendered=True)
        return _over_srgb(Color(self.hex), bg), bg

    def _opaque_srgb(self, *, rendered: bool = False) -> Color:
        if self._a != 1.0:
            raise ValueError("background must be opaque to compute an effective color")
        return Color(self._hex) if rendered else self._srgb

    def over(self, background: TCol) -> Self:
        """Composite this color over an opaque background in sRGB."""
        return type(self)(_over_srgb(self._srgb, background._opaque_srgb()))

    def mix(self, other: TCol, amount: float = 0.5) -> Self:
        """Interpolate fitted sRGB colors with premultiplied alpha.

        Finite amounts outside 0.0-1.0 use the nearest endpoint.
        """
        if not math.isfinite(amount):
            raise ValueError(f"amount must be finite, got {amount}")
        if amount <= 0.0:
            return self
        if amount >= 1.0:
            return type(self)(other._color)
        mixed = self._srgb.mix(other._srgb, amount, space=_SRGB, method="linear", premultiplied=True)
        return type(self)(mixed)

    @classmethod
    def from_lab_l(cls, target_lab_l: float, chroma: float, hue: float) -> Self:
        """Target CIELab L* before sRGB gamut mapping.

        Black and white endpoints are achromatic.
        """
        if not 0.0 <= target_lab_l <= _LAB_MAX_LIGHTNESS:
            raise ValueError(f"target_lab_l must be 0.0-{_LAB_MAX_LIGHTNESS}, got {target_lab_l}")
        _validate_chroma_and_hue(chroma, hue)
        if target_lab_l in (0.0, _LAB_MAX_LIGHTNESS):
            return cls.from_oklch(target_lab_l / _LAB_MAX_LIGHTNESS, 0.0, hue)
        hue %= _FULL_HUE_ROTATION

        def residual(ok_l: float) -> float:
            return Color(_OKLCH, [ok_l, chroma, hue]).convert(_LAB_D65).get(_CH_L) - target_lab_l

        try:
            ok_l = brentq(residual, 0.0, 1.0)
        except ValueError as exc:
            raise ValueError(f"cannot reach Lab L* {target_lab_l} at chroma {chroma} and hue {hue}") from exc
        return cls.from_oklch(ok_l, chroma, hue)

    def with_min_contrast(self, bg: TCol | Sequence[TCol], min_ratio: float) -> Self:
        """Adjust lightness so the emitted color meets min_ratio on one or more opaque backgrounds.

        Keeps the original chroma, hue, and alpha parameters. A nonpositive ratio leaves the color unchanged.
        """
        backgrounds = (bg,) if isinstance(bg, TCol) else bg
        if not backgrounds:
            raise ValueError("at least one background is required to adjust contrast")
        if not math.isfinite(min_ratio):
            raise ValueError(f"min_ratio must be finite, got {min_ratio}")
        if min_ratio <= 0.0:
            return self
        if len(backgrounds) == 1:
            return self._adjust_contrast(backgrounds[0], min_ratio)
        return self._adjust_contrast_on_surfaces(backgrounds, min_ratio)

    def _adjust_contrast(self, bg: TCol, min_ratio: float) -> Self:
        if self.rendered_contrast(bg) >= min_ratio:
            return self
        endpoints = (0.0, 1.0) if bg.lightness >= MIDPOINT_LIGHTNESS else (1.0, 0.0)
        for endpoint in endpoints:
            passing = self._with_lightness(endpoint)
            if passing.rendered_contrast(bg) >= min_ratio:
                return self._refine_contrast(bg, min_ratio, passing)
        raise ValueError(f"cannot reach {min_ratio}:1 contrast against {bg.hex} at alpha {self._a}")

    def _refine_contrast(self, bg: TCol, min_ratio: float, passing: Self) -> Self:
        """Find a passing color between self and a verified endpoint."""

        def residual(lightness: float) -> float:
            color = self._with_lightness(lightness)
            return (color if color.a == 1.0 else color.over(bg)).contrast(bg) - min_ratio

        failing_l = self._l
        passing_l = passing.lightness
        if residual(failing_l) < 0.0 <= residual(passing_l):
            failing_l = brentq(residual, min(failing_l, passing_l), max(failing_l, passing_l))
            adjusted = self._with_lightness(failing_l)
            if adjusted.rendered_contrast(bg) >= min_ratio:
                return adjusted

        return self._bisect_contrast(failing_l, passing, lambda color: color.rendered_contrast(bg) >= min_ratio)

    def _bisect_contrast(self, failing_l: float, passing: Self, meets_floor: Callable[[TCol], bool]) -> Self:
        """Find a passing color near the boundary without losing the verified endpoint."""
        passing_l = passing.lightness
        while abs(passing_l - failing_l) > _LIGHTNESS_SEARCH_TOLERANCE:
            midpoint = (passing_l + failing_l) / 2.0
            if midpoint in (passing_l, failing_l):
                break
            adjusted = self._with_lightness(midpoint)
            if meets_floor(adjusted):
                passing_l, passing = midpoint, adjusted
            else:
                failing_l = midpoint
        return passing

    def _contrast_boundary(self, background: TCol, min_ratio: float, endpoint: Self) -> Self | None:
        """Find the passing lightness closest to the background on this side of its luminance."""
        search_lighter = endpoint.lightness == 1.0

        def passes_on_side(color: TCol) -> bool:
            fg, bg = color._rendered_pair(background)
            is_lighter = fg.luminance() > bg.luminance()
            return is_lighter == search_lighter and _wcag_contrast(fg, bg) >= min_ratio

        if not passes_on_side(endpoint):
            return None
        return self._bisect_contrast(1.0 - endpoint.lightness, endpoint, passes_on_side)

    def _adjust_contrast_on_surfaces(self, backgrounds: Sequence[TCol], min_ratio: float) -> Self:
        def meets_floor(color: TCol) -> bool:
            return all(color.rendered_contrast(surface) >= min_ratio for surface in backgrounds)

        for background in sorted(backgrounds, key=self.rendered_contrast):
            color = self._adjust_contrast(background, min_ratio)
            if meets_floor(color):
                return color
        # A solution preferred by one backing can be on the wrong side for
        # another. Try a common direction if the individual adjustments miss.
        endpoints = (self._with_lightness(0.0), self._with_lightness(1.0))
        for passing in endpoints:
            if meets_floor(passing):
                return self._bisect_contrast(self._l, passing, meets_floor)
        # A shared solution can lie between backgrounds when neither endpoint passes.
        for background in backgrounds:
            for endpoint in endpoints:
                boundary = self._contrast_boundary(background, min_ratio, endpoint)
                if boundary is not None and meets_floor(boundary):
                    return boundary
        raise ValueError(f"cannot reach {min_ratio}:1 contrast on all backgrounds")

    @override
    def __eq__(self, other: object) -> bool:
        if not isinstance(other, TCol):
            return NotImplemented
        return self._hex == other._hex

    @override
    def __hash__(self) -> int:
        return hash(self._hex)

    @override
    def __repr__(self) -> str:
        return f"TCol({self._hex!r})"

    @override
    def __str__(self) -> str:
        return self._hex
