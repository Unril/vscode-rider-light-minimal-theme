"""SyntaxPalette -- generative syntax colors from OKLCH parameters.

17 syntax roles use eight hue clusters spaced 45° apart in OKLCH.

Cluster layout (seeded from string_hue, default 40° = brown):
  [0]  40°  string    brown    (#8C6C41 ≈  40°)
  [1]  85°  metadata  olive    (#808000 ≈  85°)
  [2] 130°  comment   green    (#248700 ≈ 130°)
  [3] 175°  function  green    (#00855F ≈ 175°)
  [4] 220°  field     teal     (#0093A1 ≈ 220°)
  [5] 265°  keyword   blue     (#0F54D6 ≈ 265°)
  [6] 310°  type      purple   (#6B2FBA ≈ 310°)
  [7] 355°  number    magenta  (#AB2F6B ≈ 355°)

Lightness tiers (CIELab L* targets):
  Bright  Lab L*=54  string, metadata, number, field, comment
  Mid     Lab L*=44  function, keyword, control, escape, enum_member
  Dark    Lab L*=34  type, namespace, function_decl, punct
  Ident   Lab L*=28  param
  V.dark  Lab L*=24  field_const

CIELab L* targets give roles within each tier a similar visual weight across hues. At the same OKLCH L, purple (310°) has a lower Lab L* than blue (265°).

Contrast floors:
  WCAG AA requires 4.5:1 on the rendered surface.
  Guarded roles target 5.6:1 in light and 6.5:1 in dark on the editor background to allow for highlight overlays and hex rounding.
  function_decl and field_const use their lightness tiers directly.
"""

import math
from dataclasses import dataclass
from typing import Self

from theme_gen.core.hue_series import hue_series
from theme_gen.core.tcol import TCol

# Bracket pairs, SCM graph, and markdown headings all share this count.
_HUE_SERIES_COUNT = 6

# CIELab L* targets per lightness tier (light variant).
# These produce consistent visual weight across all hues (10-point steps).
_LAB_BRIGHT = 54.0  # string, metadata, number, field, comment
_LAB_MID = 44.0  # function, keyword, control, escape, enum_member
_LAB_DARK = 34.0  # type, namespace, function_decl, punct -- structural anchors
_LAB_IDENT = 28.0  # param -- dark base text; identifiers sit below colored roles
_LAB_ANCHOR = 24.0  # field_const -- deepest anchor, constants are visually fixed

# CIELab L* targets for dark variant.
# Calibrated to produce clear visual hierarchy on dark backgrounds.
# The bright and mid tiers are two Lab L* units apart.
_DARK_LAB_BRIGHT = 60.0
_DARK_LAB_MID = 62.0
_DARK_LAB_DARK = 70.0
# Keep parameters and constants distinct while limiting their contrast on the dark editor background.
_DARK_LAB_IDENT = 72.0
_DARK_LAB_ANCHOR = 74.0

# Chroma reduction for dark variant (Hunt effect: colors appear more
# saturated at lower luminance levels, so we reduce chroma to match
# the perceived saturation of the light theme).
_DARK_CHROMA_SCALE = 0.85

# Mapping from light tier -> dark tier for substitution
_LIGHT_TO_DARK_LAB: dict[float, float] = {
    _LAB_BRIGHT: _DARK_LAB_BRIGHT,
    _LAB_MID: _DARK_LAB_MID,
    _LAB_DARK: _DARK_LAB_DARK,
    _LAB_IDENT: _DARK_LAB_IDENT,
    _LAB_ANCHOR: _DARK_LAB_ANCHOR,
}

# Chroma bands (scaled by chroma_scale)
_C_ZERO = 0.00
_C_LOW = 0.05
_C_STRING = 0.08  # muted brown for strings (Rider #8C6C41 ≈ C=0.072)
_C_MID = 0.12
_C_VIVID = 0.16  # vivid for comment, number, escape (Rider comment ≈ 0.177)
_C_ACCENT = 0.20  # keyword, type — matches Rider (#0F54D6 C=0.210, #6B2FBA C=0.203)

# Targets on the plain editor background leave headroom for highlights and hex rounding.
_LIGHT_HIGHLIGHT_FLOOR = 5.6
_DARK_HIGHLIGHT_FLOOR = 6.5
_CI_STRING = 0  # 40°  brown
_CI_META = 1  # 85°  olive
_CI_COMMENT = 2  # 130° green
_CI_FUNCTION = 3  # 175° green
_CI_FIELD = 4  # 220° teal
_CI_KEYWORD = 5  # 265° blue
_CI_TYPE = 6  # 310° purple
_CI_NUMBER = 7  # 355° magenta

# (cluster_index, lab_l_target, chroma_band, guard_contrast) per role
_SPECS: dict[str, tuple[int, float, float, bool]] = {
    # String cluster: muted brown; deprecated shares hue + strikethrough style
    "string": (_CI_STRING, _LAB_BRIGHT, _C_STRING, True),
    "deprecated": (_CI_STRING, _LAB_BRIGHT, _C_STRING, True),
    # Metadata cluster: olive annotations — bright, prominent
    "metadata": (_CI_META, _LAB_BRIGHT, _C_MID, True),
    # Comment cluster: muted green — recedes behind code (bright tier, low chroma)
    "comment": (_CI_COMMENT, _LAB_BRIGHT, _C_MID, True),
    # Function cluster: calls mid, declarations dark (no floor — already dark)
    "function": (_CI_FUNCTION, _LAB_MID, _C_MID, True),
    "function_decl": (_CI_FUNCTION, _LAB_DARK, _C_MID, False),
    # Field cluster: bright (clearly above function), enum mid, const very dark
    "field": (_CI_FIELD, _LAB_BRIGHT, _C_MID, True),
    "enum_member": (_CI_FIELD, _LAB_MID, _C_MID, True),
    "field_const": (_CI_FIELD, _LAB_ANCHOR, _C_LOW, False),
    # Keyword cluster: structural — WCAG AA required
    "keyword": (_CI_KEYWORD, _LAB_MID, _C_ACCENT, True),
    "control": (_CI_KEYWORD, _LAB_MID, _C_ACCENT, True),
    # Achromatic: punctuation recedes (dark)
    "punct": (_CI_KEYWORD, _LAB_DARK, _C_ZERO, True),
    # Param: field-family tint at low chroma — recognizable as data, darker than fields
    "param": (_CI_FIELD, _LAB_IDENT, _C_LOW, True),
    # Type cluster: structural anchors — WCAG AA required
    "type": (_CI_TYPE, _LAB_DARK, _C_ACCENT, True),
    "namespace": (_CI_TYPE, _LAB_DARK, _C_MID, True),
    "escape": (_CI_TYPE, _LAB_MID, _C_VIVID, True),
    # Number cluster: vivid magenta — bright, prominent
    "number": (_CI_NUMBER, _LAB_BRIGHT, _C_VIVID, True),
}


def editor_contrast_floor(*, is_dark: bool) -> float:
    """Base editor contrast needed to keep syntax readable on highlight overlays."""
    return _DARK_HIGHLIGHT_FLOOR if is_dark else _LIGHT_HIGHLIGHT_FLOOR


@dataclass(frozen=True)
class SyntaxPalette:
    """17 syntax color roles + foreground/background.

    Cluster hues are evenly spaced at 45° intervals.

    Lightness uses CIELab L* tiers. Guarded roles use variant-specific contrast targets so emitted colors still meet WCAG AA on editor highlights.
    """

    keyword: TCol
    control: TCol
    type: TCol
    function: TCol
    string: TCol
    number: TCol
    comment: TCol
    function_decl: TCol
    namespace: TCol
    field: TCol
    field_const: TCol
    escape: TCol
    metadata: TCol
    enum_member: TCol
    param: TCol
    punct: TCol
    deprecated: TCol
    foreground: TCol
    background: TCol
    hue_shifted: tuple[TCol, ...]
    """6 hue-rotated colors from enum_member for the SCM graph and Markdown preview headings."""

    editor_depth_colors: tuple[TCol, ...]
    """Heading and bracket colors for the editor, guarded against dark editor highlights."""

    hue_shifted_quote: tuple[TCol, ...]
    """Muted tints of hue_shifted for markdown blockquote variants: toward the background, so lighter on light and darker on dark."""

    @classmethod
    def create(
        cls,
        *,
        string_hue: float = 40.0,
        background: TCol,
        foreground: TCol | None = None,
        is_dark: bool = False,
        chroma_scale: float = 1.0,
    ) -> Self:
        """Generate all syntax colors from minimal parameters.

        string_hue sets the string cluster (40° by default). The remaining seven clusters step around the OKLCH hue wheel at 45° intervals.

        background is the editor background -- used for WCAG AA correction. foreground overrides the default foreground (black for light, light gray for dark).

        Lightness per role is set by targeting CIELab L* (see _SPECS). Contrast floors are per-role (see _SPECS and module docstring).
        """
        if not math.isfinite(string_hue):
            raise ValueError(f"string_hue must be finite, got {string_hue}")
        if not math.isfinite(chroma_scale) or chroma_scale < 0.0:
            raise ValueError(f"chroma_scale must be finite and >= 0.0, got {chroma_scale}")
        hues = [(string_hue + i * 45.0) % 360.0 for i in range(8)]
        highlight_floor = editor_contrast_floor(is_dark=is_dark)

        def _make(role: str) -> TCol:
            cluster_idx, lab_l_target, c_band, guard_contrast = _SPECS[role]
            if is_dark:
                lab_l_target = _LIGHT_TO_DARK_LAB[lab_l_target]
            hue = hues[cluster_idx]
            chrom = c_band * chroma_scale
            if is_dark:
                chrom *= _DARK_CHROMA_SCALE
            col = TCol.from_lab_l(lab_l_target, chrom, hue)
            return col.with_min_contrast(background, highlight_floor) if guard_contrast else col

        colors = {role: _make(role) for role in _SPECS}
        if foreground is None:
            # Fallback foreground -- normally provided by Theme.create() from Palette
            foreground = TCol.from_oklch(0.83, 0.0, 0.0) if is_dark else TCol.from_oklch(0.0, 0.0, 0.0)
        hue_shifted = hue_series(colors["enum_member"], _HUE_SERIES_COUNT)
        # Hue rotation can lower contrast enough to miss the dark editor highlight target.
        editor_depth_colors = (
            tuple(c.with_min_contrast(background, highlight_floor) for c in hue_shifted) if is_dark else hue_shifted
        )
        return cls(
            **colors,
            foreground=foreground,
            background=background,
            hue_shifted=hue_shifted,
            editor_depth_colors=editor_depth_colors,
            hue_shifted_quote=tuple(
                (c.much_darker if is_dark else c.much_lighter).with_chroma(0.04 * chroma_scale) for c in hue_shifted
            ),
        )
