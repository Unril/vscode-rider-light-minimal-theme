"""AnsiColors -- the 16 terminal ANSI colors for one variant, generated from standard hues.

ANSI color generation strategy for the light variant: 6 chromatic hues at standard ANSI positions in OKLCH space.

Normal: CIELab L*=45, chroma=0.15, 4.6:1 floor on emitted colors.

Bright: CIELab L*=55, chroma=0.18, 4.6:1 floor on emitted colors.

Black/white: achromatic at fixed OKLCH lightness levels. The dark variant uses lighter Lab L* targets and lower chroma (see for_dark).
"""

from dataclasses import dataclass

from theme_gen.core.tcol import TCol

# Standard ANSI hue angles (OKLCH)
_HUE_RED = 25.0
_HUE_GREEN = 145.0
_HUE_YELLOW = 85.0
_HUE_BLUE = 260.0
_HUE_MAGENTA = 320.0
_HUE_CYAN = 195.0


@dataclass(frozen=True)
class AnsiColors:
    """16 ANSI terminal colors generated from standard hues."""

    black: TCol
    red: TCol
    green: TCol
    yellow: TCol
    blue: TCol
    magenta: TCol
    cyan: TCol
    white: TCol
    bright_black: TCol
    bright_red: TCol
    bright_green: TCol
    bright_yellow: TCol
    bright_blue: TCol
    bright_magenta: TCol
    bright_cyan: TCol
    bright_white: TCol

    @classmethod
    def for_light(cls, background: TCol) -> AnsiColors:
        # Keep terminal white slots light for tools that use them as neutral decorations.
        return cls._build(background, normal=(45.0, 0.15), bright=(55.0, 0.18), neutrals=(0.25, 0.80, 0.95))

    @classmethod
    def for_dark(cls, background: TCol) -> AnsiColors:
        # Lift the black slot above the dark background so dim graph lines remain visible.
        return cls._build(background, normal=(60.0, 0.13), bright=(68.0, 0.15), neutrals=(0.30, 0.75, 0.90))

    @classmethod
    def _build(
        cls,
        background: TCol,
        *,
        normal: tuple[float, float],
        bright: tuple[float, float],
        neutrals: tuple[float, float, float],
    ) -> AnsiColors:
        def chromatic(target: tuple[float, float], hue: float) -> TCol:
            lightness, chroma = target
            return TCol.from_lab_l(lightness, chroma, hue).with_min_contrast(background, 4.6)

        black, white, bright_white = neutrals
        return cls(
            black=TCol.from_oklch(black, 0.0, 0.0),
            red=chromatic(normal, _HUE_RED),
            green=chromatic(normal, _HUE_GREEN),
            yellow=chromatic(normal, _HUE_YELLOW),
            blue=chromatic(normal, _HUE_BLUE),
            magenta=chromatic(normal, _HUE_MAGENTA),
            cyan=chromatic(normal, _HUE_CYAN),
            white=TCol.from_oklch(white, 0.0, 0.0),
            bright_black=TCol.from_oklch(0.45, 0.0, 0.0),
            bright_red=chromatic(bright, _HUE_RED),
            bright_green=chromatic(bright, _HUE_GREEN),
            bright_yellow=chromatic(bright, _HUE_YELLOW),
            bright_blue=chromatic(bright, _HUE_BLUE),
            bright_magenta=chromatic(bright, _HUE_MAGENTA),
            bright_cyan=chromatic(bright, _HUE_CYAN),
            bright_white=TCol.from_oklch(bright_white, 0.0, 0.0),
        )
