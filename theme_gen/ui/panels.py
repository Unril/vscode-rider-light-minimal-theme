"""PanelSection -- panel body, status bar, title bar, menu, command center.

Surface routing (single-surface panel, floating content):
  panel body + header + output + stickyScroll -> p.panel_bg  (one tier; no
    inversion where header looks "sunken" relative to body)
  commandCenter                               -> p.background  (editor surface;
    this widget sits in the title bar above the editor)
  panel section headers                       -> p.panel_bg    (matches tab row)
  title bar                                   -> p.panel_bg    (groups with tabs)
  status bar                                  -> p.surface_sunken  (deepest chrome)
  menu body                                   -> p.surface_elevated  (popup elevation)

The "panel" here is the bottom-dock panel (Terminal / Problems / Output / Debug
Console). Putting all its surfaces on panel_bg makes it read as one slab with
floating tabs, matching how the auxiliary (chat) panel is also routed.

Inner dividers (section headers, input borders, picker/command center edges) use
border_subtle so the panel's own outer edge stays loud via p.border.
"""

from typing import override

from theme_gen.core.tcol import TCol
from theme_gen.palette.theme import Theme
from theme_gen.ui.protocol import UISection


class PanelSection(UISection):
    @override
    def build(self, theme: Theme) -> dict[str, TCol]:
        p = theme.palette
        e = theme.editor
        fg = p.foreground

        return {
            # The panel body and title bar share the panel surface.
            "panel.background": p.panel_bg,
            "panel.border": p.border,
            "panelTitle.activeBorder": p.accent,
            "panelTitle.activeForeground": fg,
            "panelTitle.inactiveForeground": p.fg_muted,
            # panelTitle.border: transparent for the same reason as
            # editorGroupHeader.tabsBorder -- the border between panel tab strip
            # and panel body bleeds through on hover state changes.
            "panelTitle.border": p.transparent,
            "panelInput.border": p.border_subtle,
            "panelSectionHeader.background": p.panel_bg,
            "panelSectionHeader.foreground": fg,
            "panelSectionHeader.border": p.border_subtle,
            "panelSection.border": p.border_subtle,
            # Panel content areas -- same surface as panel body
            "outputView.background": p.panel_bg,
            "outputViewStickyScroll.background": p.panel_bg,
            # Sticky scroll in panel -- inherits panel surface
            "panelStickyScroll.background": p.panel_bg,
            "panelStickyScroll.border": p.border_subtle,
            # Status Bar -- SUNKEN (matches activity bar; anchors window bottom)
            "statusBar.background": p.surface_sunken,
            "statusBar.foreground": fg,
            # statusBar.border: transparent -- the surface depth change from
            # panel/editor to surface_sunken already separates the regions.
            # A visible border bleeds through when status bar items are hovered.
            "statusBar.border": p.transparent,
            "statusBar.debuggingBackground": e.chrome.debug_bg,
            "statusBar.debuggingForeground": p.fg_on_accent,
            "statusBar.noFolderBackground": p.surface_sunken,
            "statusBar.noFolderForeground": fg,
            "statusBar.focusBorder": p.accent,
            "statusBarItem.hoverBackground": p.status_hover_bg,
            "statusBarItem.hoverForeground": fg,
            "statusBarItem.activeBackground": p.status_active_bg,
            "statusBarItem.compactHoverBackground": p.border_subtle,
            "statusBarItem.focusBorder": p.accent,
            "statusBarItem.errorBackground": p.error,
            "statusBarItem.errorForeground": p.fg_on_accent,
            "statusBarItem.errorHoverBackground": p.status_error_hover_bg,
            "statusBarItem.errorHoverForeground": p.fg_on_accent,
            "statusBarItem.warningBackground": p.warning,
            "statusBarItem.warningForeground": p.fg_on_accent,
            "statusBarItem.warningHoverBackground": p.status_warning_hover_bg,
            "statusBarItem.warningHoverForeground": p.fg_on_accent,
            # Prominent entries need a stronger tint than regular entries and a distinct hover state.
            "statusBarItem.prominentBackground": p.status_prominent_bg,
            "statusBarItem.prominentForeground": fg,
            "statusBarItem.prominentHoverBackground": p.status_prominent_hover_bg,
            "statusBarItem.prominentHoverForeground": fg,
            "statusBarItem.remoteBackground": p.status_hover_bg,
            "statusBarItem.remoteForeground": fg,
            "statusBarItem.remoteHoverBackground": p.status_active_bg,
            "statusBarItem.remoteHoverForeground": fg,
            # Offline state -- agent editors show this frequently; use the muted
            # disabled foreground so it reads as "not quite available" without alarm.
            "statusBarItem.offlineBackground": p.panel_bg,
            "statusBarItem.offlineForeground": p.fg_muted,
            "statusBarItem.offlineHoverBackground": p.hover_bg_opaque,
            "statusBarItem.offlineHoverForeground": fg,
            # Title Bar -- SUBTLE panel (matches tab row / sidebar header)
            "titleBar.activeBackground": p.panel_bg,
            "titleBar.activeForeground": fg,
            "titleBar.inactiveBackground": p.panel_bg,
            "titleBar.inactiveForeground": p.fg_muted,
            # titleBar.border: transparent -- title bar and tab strip are both
            # on panel_bg, so no border is needed between them. A visible line
            # would bleed through when menubar items are hovered.
            "titleBar.border": p.transparent,
            # Menu -- explicitly anchored to prevent OS-native dark-mode
            # fallback on Windows/Linux (Electron native menus can inherit
            # system colors when these are undefined).
            "menu.background": p.surface_elevated,
            "menu.foreground": fg,
            "menu.selectionBackground": p.selection_bg,
            "menu.selectionForeground": fg,
            "menu.separatorBackground": p.popup_separator,
            "menu.border": p.border,
            "menubar.selectionBackground": p.selection_bg,
            "menubar.selectionForeground": fg,
            # Command Center
            "commandCenter.foreground": fg,
            "commandCenter.activeForeground": fg,
            "commandCenter.background": p.background,
            "commandCenter.activeBackground": p.hover_bg_opaque,
            "commandCenter.debuggingBackground": e.chrome.debug_command_bg,
            "commandCenter.border": p.border_subtle,
            "commandCenter.activeBorder": p.accent,
            "commandCenter.inactiveForeground": p.fg_muted,
            "commandCenter.inactiveBorder": p.border_subtle,
            # Banner -- horizontal strip below title bar for workspace warnings,
            # update prompts, restricted-mode notices. Use panel_bg so it reads as
            # chrome (not an editor surface) with accent icon for the severity cue.
            "banner.background": p.panel_bg,
            "banner.foreground": fg,
            "banner.iconForeground": p.accent,
        }
