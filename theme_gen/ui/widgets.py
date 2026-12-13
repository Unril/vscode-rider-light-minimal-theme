"""WidgetSection -- editor widgets, suggest, peek, quick picker, notifications, settings.

Widget borders use the neutral palette. Peek View uses an accent border.
"""

from typing import override

from theme_gen.core.tcol import TCol
from theme_gen.palette.theme import Theme
from theme_gen.ui.protocol import UISection


class WidgetSection(UISection):
    @override
    def build(self, theme: Theme) -> dict[str, TCol]:
        p = theme.palette
        e = theme.editor
        fg = p.foreground

        return {
            "editorWidget.background": p.surface_elevated,
            "editorWidget.border": p.border,
            "editorWidget.foreground": fg,
            "editorActionList.background": p.surface_elevated,
            "editorActionList.foreground": fg,
            "editorActionList.focusBackground": p.selection_bg,
            "editorActionList.focusForeground": fg,
            "editorSuggestWidget.background": p.surface_elevated,
            "editorSuggestWidget.border": p.border,
            "editorSuggestWidget.foreground": fg,
            "editorSuggestWidget.selectedBackground": p.selection_bg,
            "editorSuggestWidget.selectedForeground": fg,
            "editorSuggestWidget.selectedIconForeground": p.fg_icon,
            "editorSuggestWidget.highlightForeground": p.accent,
            "editorSuggestWidget.focusHighlightForeground": p.match_fg,
            # Hover widget — slightly elevated surface
            "editorHoverWidget.background": p.surface_elevated,
            "editorHoverWidget.border": p.border,
            "editorHoverWidget.foreground": fg,
            "editorHoverWidget.highlightForeground": p.accent,
            # Hover widget status bar -- the "⌘ click to go to definition" hint
            # at the bottom. Grounded on panel_bg so it reads as a footer strip
            # rather than floating text at the popup's edge.
            "editorHoverWidget.statusBarBackground": p.panel_bg,
            # Quick input / command palette
            "quickInput.background": p.surface_elevated,
            "quickInput.foreground": fg,
            "quickInputTitle.background": p.panel_bg,
            # Peek view — accent border is intentional design element
            "peekView.border": p.accent,
            "peekViewEditor.background": p.panel_bg,
            "peekViewEditorGutter.background": p.panel_bg,
            "peekViewEditorStickyScroll.background": p.panel_bg,
            "peekViewEditorStickyScrollGutter.background": p.panel_bg,
            "peekViewResult.background": p.panel_bg,
            "peekViewTitle.background": p.panel_bg,
            "peekViewResult.selectionBackground": p.selection_bg,
            "peekViewResult.selectionForeground": fg,
            "peekViewTitleLabel.foreground": fg,
            "peekViewTitleDescription.foreground": p.fg_muted,
            "peekViewResult.fileForeground": fg,
            "peekViewResult.lineForeground": p.fg_muted,
            "peekViewEditor.matchHighlightBackground": e.widgets.peek_editor_match,
            "peekViewEditor.matchHighlightBorder": e.widgets.peek_editor_match_border,
            "peekViewResult.matchHighlightBackground": e.widgets.peek_result_match,
            # Notifications -- elevated (float on top of the UI)
            "notifications.background": p.surface_elevated,
            "notifications.foreground": fg,
            "notificationCenterHeader.background": p.panel_bg,
            "notificationCenterHeader.foreground": fg,
            "notificationsErrorIcon.foreground": p.error,
            "notificationsWarningIcon.foreground": p.warning,
            "notificationsInfoIcon.foreground": p.accent,
            "notificationLink.foreground": p.accent,
            "notificationCenter.border": p.border,
            "notificationToast.border": p.border,
            "notifications.border": p.border_subtle,
            # Quick picker
            "quickInputList.focusBackground": p.selection_bg,
            "quickInputList.focusForeground": fg,
            "quickInputList.focusIconForeground": p.fg_icon,
            "pickerGroup.border": p.popup_separator,
            "pickerGroup.foreground": p.fg_muted,
            # Toolbar
            "toolbar.hoverBackground": p.hover_bg_neutral,
            "toolbar.activeBackground": p.selection_bg,
            # Search editor -- input edge uses `border` (not `border_subtle`)
            # so the field reads as interactive.
            "searchEditor.textInputBorder": p.border,
            # Settings
            "settings.dropdownBackground": p.surface_elevated,
            "settings.dropdownBorder": p.border,
            "settings.headerForeground": fg,
            "settings.headerBorder": p.border_subtle,
            "settings.checkboxBackground": p.background,
            "settings.checkboxForeground": fg,
            "settings.checkboxBorder": p.secondary_button_border,
            "settings.numberInputBackground": p.background,
            "settings.textInputBackground": p.background,
            # Settings inputs -- input edge uses `border` (not `border_subtle`)
            # so the field reads as interactive.
            "settings.numberInputBorder": p.border,
            "settings.textInputBorder": p.border,
            "settings.modifiedItemIndicator": e.widgets.settings_modified,
            "settings.rowHoverBackground": p.hover_bg_neutral,
            "settings.focusedRowBackground": p.list_focus_bg,
            "settings.focusedRowBorder": p.accent,
            "settings.sashBorder": p.border_subtle,
            # Welcome page
            "welcomePage.tileBackground": p.panel_bg,
            "welcomePage.tileHoverBackground": p.welcome_tile_hover,
            # Action bar
            "actionBar.toggledBackground": p.border_subtle,
        }
