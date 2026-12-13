"""BaseSection -- root colors, text, button, input, dropdown, scrollbar, badge, progress."""

from typing import override

from theme_gen.core.tcol import TCol
from theme_gen.palette.theme import Theme
from theme_gen.ui.protocol import UISection


class BaseSection(UISection):
    @override
    def build(self, theme: Theme) -> dict[str, TCol]:
        p = theme.palette
        fg = p.foreground
        button_bg, button_hover_bg = p.primary_button_fills

        return {
            "foreground": fg,
            "focusBorder": p.accent,
            "sash.hoverBorder": p.accent,
            "widget.shadow": p.shadow,
            "widget.border": p.border,
            "selection.background": p.selection_bg,
            "icon.foreground": p.fg_icon,
            "descriptionForeground": p.fg_muted,
            "errorForeground": p.error,
            "disabledForeground": p.fg_disabled,
            # Text links share the active accent with editor links.
            "textLink.foreground": p.accent,
            "textLink.activeForeground": p.accent_hover,
            "textBlockQuote.background": p.panel_bg,
            "textBlockQuote.border": p.border,
            "textCodeBlock.background": p.panel_bg,
            # Markdown preview alerts
            "markdownAlert.note.foreground": p.accent,
            "markdownAlert.tip.foreground": p.success,
            "markdownAlert.important.foreground": theme.syntax.type,
            "markdownAlert.warning.foreground": p.warning,
            "markdownAlert.caution.foreground": p.error,
            "textPreformat.foreground": fg,
            "textPreformat.background": p.panel_bg,
            "textSeparator.foreground": p.text_separator,
            # The native Mermaid preview uses these for labels, edges and group outlines.
            "charts.foreground": fg,
            "chart.line": p.accent,
            "chart.guide": p.fg_muted,
            # Button
            "button.background": button_bg,
            "button.foreground": p.fg_on_accent,
            "button.border": p.shadow,
            "button.hoverBackground": button_hover_bg,
            "button.secondaryBackground": p.btn_secondary_bg,
            "button.secondaryForeground": fg,
            # Secondary hover stays in the neutral family -- using accent blue
            # would create false primary-action affordance on Cancel/Dismiss buttons.
            "button.secondaryHoverBackground": p.border_subtle,
            "button.secondaryBorder": p.secondary_button_border,
            "button.separator": p.fg_on_accent.a25,
            "checkbox.background": p.background,
            "checkbox.foreground": fg,
            "checkbox.border": p.secondary_button_border,
            "checkbox.selectBackground": p.background,
            "checkbox.selectBorder": p.accent,
            "checkbox.disabled.background": p.panel_bg,
            "checkbox.disabled.foreground": p.fg_disabled,
            "radio.activeForeground": fg,
            "radio.activeBackground": p.selection_bg,
            "radio.activeBorder": p.accent,
            "radio.inactiveForeground": p.fg_muted,
            "radio.inactiveBackground": p.background,
            "radio.inactiveBorder": p.secondary_button_border,
            "radio.inactiveHoverBackground": p.hover_bg_neutral,
            # Input
            "input.background": p.background,
            # Input/dropdown/search borders use `border` (not `border_subtle`) so
            # the field edge is a meaningful affordance. Still below the strict
            # 3:1 non-text threshold at ~1.42:1, but a meaningful improvement
            # over 1.21:1 subtle. Stronger focus state (p.accent) remains the
            # keyboard navigation cue.
            "input.border": p.border,
            "input.foreground": fg,
            "input.placeholderForeground": p.fg_muted,
            "inputOption.activeBorder": p.accent,
            "inputOption.activeBackground": p.selection_bg,
            "inputOption.activeForeground": fg,
            "inputOption.hoverBackground": p.hover_bg_neutral,
            "inputValidation.errorBackground": p.error_bg,
            "inputValidation.errorForeground": p.validation_error_fg,
            "inputValidation.errorBorder": p.error_border,
            "inputValidation.warningBackground": p.warn_bg,
            "inputValidation.warningForeground": p.validation_warning_fg,
            "inputValidation.warningBorder": p.warn_border,
            "inputValidation.infoBackground": p.info_bg,
            "inputValidation.infoForeground": p.validation_info_fg,
            "inputValidation.infoBorder": p.info_border,
            # Dropdown (menu inherits from these)
            "dropdown.background": p.surface_elevated,
            "dropdown.border": p.border,
            "dropdown.foreground": fg,
            "dropdown.listBackground": p.surface_elevated,
            # Scrollbar
            "scrollbar.shadow": p.shadow,
            "scrollbarSlider.background": p.scrollbar_thumb,
            "scrollbarSlider.hoverBackground": p.scrollbar_hover,
            "scrollbarSlider.activeBackground": p.scrollbar_active,
            # Badge / Progress
            "badge.background": p.accent,
            "badge.foreground": p.fg_on_accent,
            "progressBar.background": p.accent,
            # Keybinding labels -- "keycap" appearance in command palette.
            # panel_bg background + border_subtle top/side + border bottom gives
            # a subtle 3D physical-key effect consistent with the surface system.
            "keybindingLabel.foreground": fg,
            "keybindingLabel.background": p.panel_bg,
            "keybindingLabel.border": p.border_subtle,
            "keybindingLabel.bottomBorder": p.border,
        }
