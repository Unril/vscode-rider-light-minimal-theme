"""ListSection -- list/tree, activity bar, sidebar.

Surface routing:
  activity bar            ->  surface_sunken  (deepest chrome, anchors window edge)
  sidebar / tree body     ->  panel_bg        (subtle, distinct from editor)
  list hover              ->  hover_bg_neutral (quiet gray -- routine hover)
  list active selection   ->  selection_bg    (accent-tinted -- focused state)
  list inactive selection ->  inactive_list_bg (weaker tint to show focus loss)
  list focus (keyboard)   ->  list_focus_bg   (own tint and focus outline)
"""

from typing import override

from theme_gen.core.tcol import TCol
from theme_gen.palette.theme import Theme
from theme_gen.ui.protocol import UISection


class ListSection(UISection):
    @override
    def build(self, theme: Theme) -> dict[str, TCol]:
        p = theme.palette
        fg = p.foreground

        return {
            # Lists — hover is neutral, selection is accent-tinted for clear distinction
            "list.activeSelectionBackground": p.selection_bg,
            "list.activeSelectionForeground": fg,
            "list.focusBackground": p.list_focus_bg,
            "list.focusForeground": fg,
            "list.hoverBackground": p.hover_bg_neutral,
            "list.hoverForeground": fg,
            "list.inactiveSelectionBackground": p.inactive_list_bg,
            "list.inactiveSelectionForeground": fg,
            "list.inactiveSelectionIconForeground": fg,
            "list.highlightForeground": p.match_fg,
            "list.activeSelectionIconForeground": fg,
            "list.errorForeground": p.list_foreground(p.error),
            "list.warningForeground": p.list_foreground(p.warning),
            "list.focusOutline": p.accent,
            "list.focusAndSelectionOutline": p.accent,
            "list.focusHighlightForeground": p.match_fg,
            "list.filterMatchBackground": p.secondary.a15,
            "list.dropBackground": p.list_drop_bg,
            "list.inactiveFocusBackground": p.hover_bg_neutral,
            "listFilterWidget.background": p.surface_elevated,
            "listFilterWidget.outline": p.accent,
            "listFilterWidget.noMatchesOutline": p.error,
            "listFilterWidget.shadow": p.shadow,
            # Tree indent guides -- a12 gives ~10% perceived darkness on panel_bg.
            # Stronger than editor-indent-guide scale because sidebar text is smaller
            # and navigation benefits from clear hierarchy, but not so strong that
            # the guides dominate the content.
            "tree.indentGuidesStroke": p.foreground.with_alpha(0.12),
            # Inactive branch guides (folders not containing the currently-focused item)
            # -- half the strength so the active branch path visually leads the eye.
            "tree.inactiveIndentGuidesStroke": p.foreground.with_alpha(0.06),
            # Activity Bar -- SUNKEN (deepest chrome, anchors the window)
            "activityBar.background": p.surface_sunken,
            "activityBar.foreground": fg,
            "activityBar.inactiveForeground": p.fg_muted,
            "activityBar.border": p.border_subtle,  # surface contrast does the separation; line stays quiet
            "activityBar.activeBorder": p.accent,
            "activityBar.activeFocusBorder": p.accent,
            "activityBar.activeBackground": p.selection_bg,
            "activityBarBadge.background": p.accent,
            "activityBarBadge.foreground": p.fg_on_accent,
            # Activity Bar Top (when positioned at top) -- same sunken treatment
            "activityBarTop.foreground": fg,
            "activityBarTop.inactiveForeground": p.fg_muted,
            "activityBarTop.activeBorder": p.accent,
            "activityBarTop.background": p.surface_sunken,
            "activityBarTop.activeBackground": p.selection_bg,
            # Side Bar -- SUBTLE panel (one level above sunken, below editor)
            # Outer edge uses `border` (not border_subtle) because the adjacent surface
            # (editor at L=0.995) is 3% lighter than panel_bg (L=0.965). That's enough
            # for surface-depth perception but too subtle for pane boundaries -- a stronger
            # line divides "sidebar region" from "editor region" clearly.
            # This routing also governs the auxiliary bar (secondary sidebar) since VS Code
            # reuses sideBar.background/border for it -- no dedicated auxiliaryBar.* keys exist.
            "sideBar.background": p.panel_bg,
            "sideBar.foreground": fg,
            "sideBar.border": p.border,
            "sideBarTitle.foreground": fg,
            "sideBarTitle.background": p.panel_bg,
            "sideBarSectionHeader.foreground": fg,
            "sideBarSectionHeader.background": p.panel_bg,
            # Header-to-body divider is intentionally invisible: header and body
            # share the same surface (panel_bg), so the only cue between them
            # should be typography, not a line. A visible divider fragmented what
            # is semantically one region (the sidebar panel).
            "sideBarSectionHeader.border": p.transparent,
            "sideBar.dropBackground": p.hover_bg,
            # Sticky scroll in sidebar
            "sideBarStickyScroll.background": p.panel_bg,
            "sideBarStickyScroll.border": p.border_subtle,
        }
