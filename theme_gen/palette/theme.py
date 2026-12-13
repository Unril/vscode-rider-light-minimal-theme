"""Theme -- top-level frozen dataclass composing all palettes."""

from dataclasses import dataclass
from functools import cached_property
from typing import Self

from theme_gen.core.tcol import TCol
from theme_gen.palette.editor import EditorPalette
from theme_gen.palette.palette import TEXT_CONTRAST_FLOOR, Palette
from theme_gen.palette.syntax import SyntaxPalette, editor_contrast_floor


@dataclass(frozen=True)
class Theme:
    """Top-level theme: palette + syntax + editor + variant flag."""

    palette: Palette
    syntax: SyntaxPalette
    editor: EditorPalette
    is_dark: bool

    @cached_property
    def syntax_error(self) -> TCol:
        """Error foreground for code that also appears over editor highlights."""
        return self.palette.error.with_min_contrast(
            self.palette.background, editor_contrast_floor(is_dark=self.is_dark)
        )

    @property
    def markdown_table_code(self) -> TCol:
        """Use the comment hue with AA contrast on both preview table row backgrounds."""
        return self.syntax.comment.with_min_contrast(
            (self.palette.background, self.palette.panel_bg), TEXT_CONTRAST_FLOOR
        )

    @classmethod
    def create(
        cls,
        *,
        accent_hue: float = 262.0,
        is_dark: bool = False,
    ) -> Self:
        """Build full theme chain from accent_hue + variant."""
        palette = Palette.for_dark(accent_hue) if is_dark else Palette.for_light(accent_hue)

        syntax = SyntaxPalette.create(
            background=palette.background,
            foreground=palette.foreground,
            is_dark=is_dark,
        )
        editor = EditorPalette.create(syntax, palette)
        return cls(
            palette=palette,
            syntax=syntax,
            editor=editor,
            is_dark=is_dark,
        )
