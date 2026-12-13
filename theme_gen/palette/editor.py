"""EditorPalette -- editor chrome colors derived from palette base colors.

All values are derived from Palette seed colors using TCol lightness/chroma/alpha
steps. No hardcoded hex values.

Sub-palettes group related fields:
  SymbolColors   -- symbol icon colors mapped from syntax roles
  OutputColors   -- Output and log file tokens
  EditorChrome   -- caret, line numbers, brackets, guides, inlay hints
  SelectionColors -- selections, highlights, and diff backgrounds
  WidgetColors   -- status bar, peek view, settings, chat, notebook
  AnsiColors     -- terminal ANSI colors (palette/ansi.py)
"""

from dataclasses import dataclass
from typing import Self

from theme_gen.core.tcol import TCol
from theme_gen.palette.ansi import AnsiColors
from theme_gen.palette.palette import TEXT_CONTRAST_FLOOR, Palette
from theme_gen.palette.syntax import SyntaxPalette

# Match editor overlay visibility to the variant's background.
_ALPHA_LIGHT = (0.05, 0.15, 0.25)
_ALPHA_DARK = (0.10, 0.18, 0.35)


def _tint(color: TCol, *, is_dark: bool) -> TCol:
    """Shift a color toward the background: darker on dark, lighter on light."""
    return color.much_darker if is_dark else color.much_lighter


def _overlay(color: TCol, level: int, *, is_dark: bool) -> TCol:
    """Apply alpha overlay at level 0/1/2, scaled for dark backgrounds."""
    alphas = _ALPHA_DARK if is_dark else _ALPHA_LIGHT
    return color.with_alpha(alphas[level])


@dataclass(frozen=True)
class SymbolColors:
    """Symbol icon colors mapped from syntax roles."""

    cls: TCol  # class/struct
    function: TCol
    interface: TCol
    variable: TCol
    constant: TCol
    enum: TCol
    enum_member: TCol
    property: TCol
    keyword: TCol
    namespace: TCol
    string: TCol
    number: TCol


@dataclass(frozen=True)
class OutputColors:
    """Log levels and timestamps in the editor and Output panel."""

    info: TCol
    warn: TCol
    error: TCol
    debug: TCol
    timestamp: TCol


@dataclass(frozen=True)
class EditorChrome:
    """Editor surface colors: caret, guides, brackets, inlay hints."""

    caret: TCol
    caret_row: TCol
    line_num: TCol
    indent_guide: TCol
    indent_guide_active: TCol
    bracket_match: TCol
    bracket_match_border: TCol
    whitespace: TCol
    ruler: TCol
    inlay_bg: TCol
    inlay_fg: TCol
    codelens: TCol
    stack_frame: TCol
    stack_focused: TCol
    debug_bg: TCol
    debug_command_bg: TCol


@dataclass(frozen=True)
class SelectionColors:
    """Editor selections, highlights, and diff backgrounds."""

    primary: TCol  # editor selection
    inactive: TCol  # inactive editor selection
    highlight: TCol  # other occurrences of selected text
    word_read: TCol  # symbol read-access highlight
    word_write: TCol  # symbol write-access highlight
    word_text: TCol  # textual occurrence highlight (secondary accent)
    # hover_bg is a faint accent wash used for three editor decorations that
    # can light up many rows at once: range highlight (find/goto), hover
    # highlight (word under mouse), and fold background. Sharing one value
    # keeps the "faint wash" signal uniform; splitting later is an easy edit.
    hover_bg: TCol
    find_match: TCol  # current find match
    find_hl: TCol  # other find matches
    diff_insert: TCol
    diff_remove: TCol
    diff_insert_line: TCol
    diff_remove_line: TCol
    find_ruler: TCol  # find match in overview ruler
    ruler_read: TCol
    ruler_write: TCol
    ruler_text: TCol
    ruler_selection: TCol
    ruler_range: TCol


@dataclass(frozen=True)
class WidgetColors:
    """UI chrome for peek view, settings, chat, and notebook."""

    peek_editor_match: TCol
    peek_editor_match_border: TCol
    peek_result_match: TCol
    settings_modified: TCol
    chat_edited_fg: TCol
    notebook_cell_bg: TCol
    slash_cmd_fg: TCol
    chat_lines_add: TCol
    chat_lines_remove: TCol


@dataclass(frozen=True)
class EditorPalette:
    """Editor chrome colors bridging syntax and UI.

    Composed of six sub-palettes for logical grouping.
    Consumers access fields via sub-palette: ``e.chrome.caret``, ``e.selection.primary``, etc.
    """

    symbols: SymbolColors
    output: OutputColors
    chrome: EditorChrome
    selection: SelectionColors
    widgets: WidgetColors
    ansi: AnsiColors

    @classmethod
    def create(cls, syntax: SyntaxPalette, palette: Palette) -> Self:
        """Derive all editor chrome from palette base colors."""
        accent = palette.accent
        secondary = palette.secondary
        warning = palette.warning
        success = palette.success
        error = palette.error

        is_dark = palette.is_dark

        # Use restrained washes under syntax and visible borders for precise highlights.
        background = palette.background
        bracket_match = secondary.with_alpha(0.15 if is_dark else 0.08).over(background)
        stack_frame = warning.with_alpha(0.15 if is_dark else 0.08).over(background)
        stack_focused = success.with_alpha(0.14 if is_dark else 0.10).over(background)
        find_match = accent.with_alpha(0.15 if is_dark else 0.12).over(background)
        notebook_base = _tint(accent, is_dark=is_dark).muted.a80

        panel_bg = palette.panel_bg
        primary = _overlay(accent, 1, is_dark=is_dark)
        inactive = accent.with_alpha(0.10 if is_dark else 0.08)
        # The log grammar is shared by Output channels and files opened in the editor.
        output_surfaces = tuple(
            surface for base in (panel_bg, background) for surface in (base, primary.over(base), inactive.over(base))
        )

        # Symbols appear in the sidebar, outline, breadcrumbs and symbol picker.
        def _sym(c: TCol) -> TCol:
            return c.with_min_contrast(panel_bg, TEXT_CONTRAST_FLOOR)

        symbol_type = _sym(syntax.type)
        symbol_field = _sym(syntax.field)

        return cls(
            symbols=SymbolColors(
                cls=symbol_type,
                function=_sym(syntax.function),
                interface=symbol_type,
                variable=symbol_field,
                constant=symbol_field,
                enum=symbol_type,
                enum_member=_sym(syntax.enum_member),
                property=symbol_field,
                keyword=_sym(syntax.keyword),
                namespace=_sym(syntax.namespace),
                string=_sym(syntax.string),
                number=_sym(syntax.number),
            ),
            output=OutputColors(
                info=accent.with_min_contrast(output_surfaces, TEXT_CONTRAST_FLOOR),
                warn=warning.with_min_contrast(output_surfaces, TEXT_CONTRAST_FLOOR),
                error=error.with_min_contrast(output_surfaces, TEXT_CONTRAST_FLOOR),
                debug=palette.fg_muted.with_min_contrast(output_surfaces, TEXT_CONTRAST_FLOOR),
                timestamp=syntax.comment.with_min_contrast(output_surfaces, TEXT_CONTRAST_FLOOR),
            ),
            chrome=EditorChrome(
                caret=accent,
                caret_row=_overlay(palette.foreground, 0, is_dark=is_dark),
                # Line numbers are structural navigation, not "disabled" chrome -- use
                # fg_muted (WCAG-AA-passing) so they stay legible at small sizes.
                line_num=palette.fg_muted,
                # Indent guides -- inactive at 5% so deeply-nested code (Python
                # especially) doesn't develop a zebra-stripe pattern. Active stays
                # at 25% so the current scope is clearly highlighted -- 5x the
                # inactive alpha gives unambiguous focus without visual noise from
                # uninvolved branches. Bumped from a15 inactive (review found 15%
                # produced visible vertical stripes in long indented blocks).
                indent_guide=palette.foreground.a05,
                indent_guide_active=palette.foreground.a25,
                whitespace=palette.fg_disabled,
                ruler=palette.foreground.a25,  # stronger than indent_guide so ruler is distinguishable
                # Inlay hints: alpha background so hints composite over
                # selection/find-match highlights instead of punching opaque
                # holes through them. Light uses 8% fg (visible pill on white);
                # dark uses 10% fg (slightly stronger to register on dark bg).
                inlay_bg=palette.foreground.with_alpha(0.08) if not is_dark else palette.foreground.with_alpha(0.10),
                inlay_fg=palette.fg_muted,
                codelens=palette.fg_muted,
                bracket_match=bracket_match,
                bracket_match_border=secondary.soft,  # crisper than tinted form -- bracket-match is a key reading cue
                stack_frame=stack_frame,
                stack_focused=stack_focused,
                debug_bg=success.muted,
                debug_command_bg=success.with_alpha(0.18 if is_dark else 0.08),
            ),
            selection=SelectionColors(
                primary=primary,
                # Keep the inactive selection and its other occurrences below
                # the current find match and focused selection.
                inactive=inactive,
                highlight=accent.with_alpha(0.12 if is_dark else 0.10),
                # Neutral reads and warm writes are visually distinct from blue selection.
                word_read=palette.foreground.with_alpha(0.10 if is_dark else 0.06),
                word_write=secondary.with_alpha(0.14 if is_dark else 0.10),
                word_text=secondary.with_alpha(0.08 if is_dark else 0.06),
                hover_bg=accent.with_alpha(0.08) if is_dark else _overlay(accent, 0, is_dark=False),
                find_match=find_match,
                find_hl=warning.with_alpha(0.12 if is_dark else 0.09),
                # The editor stacks word and line tints. Inline chat and testing keep the palette defaults.
                diff_insert=palette.diff_insert.with_alpha(0.14) if is_dark else palette.diff_insert,
                diff_remove=palette.diff_remove.with_alpha(0.14) if is_dark else palette.diff_remove,
                diff_insert_line=palette.diff_insert_line.with_alpha(0.06) if is_dark else palette.diff_insert_line,
                diff_remove_line=palette.diff_remove_line.with_alpha(0.06) if is_dark else palette.diff_remove_line,
                find_ruler=warning.a50,
                ruler_read=palette.fg_muted.with_alpha(0.72),
                ruler_write=secondary.a80,
                ruler_text=secondary.with_alpha(0.76),
                ruler_selection=accent.a80,
                ruler_range=accent.with_alpha(0.78),
            ),
            widgets=WidgetColors(
                # Soften the current line under word highlights. The border identifies the match.
                peek_editor_match=(panel_bg if is_dark else background).with_alpha(0.75),
                peek_editor_match_border=warning.with_alpha(0.60),
                peek_result_match=warning.a25,
                settings_modified=secondary.vivid,
                chat_edited_fg=secondary.shade(700) if not is_dark else secondary.shade(300),
                notebook_cell_bg=notebook_base,
                slash_cmd_fg=accent.darker.vivid if not is_dark else palette.accent_hover,
                # VS Code requires translucent chat diff counts. Measure contrast over the sidebar.
                chat_lines_add=success.a80.with_min_contrast(palette.panel_bg, TEXT_CONTRAST_FLOOR),
                chat_lines_remove=error.a80.with_min_contrast(palette.panel_bg, TEXT_CONTRAST_FLOOR),
            ),
            ansi=AnsiColors.for_dark(palette.background) if is_dark else AnsiColors.for_light(palette.background),
        )
