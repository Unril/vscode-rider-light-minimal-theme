"""JavaScriptLang -- JavaScript/JSX TextMate overrides."""

from typing import override

from theme_gen.lang.protocol import BaseLanguage, TokenColorRule, tcr
from theme_gen.palette.theme import Theme


def script_rules(theme: Theme, suffix: str) -> list[TokenColorRule]:
    """Build import and constructor rules for the language and its JSX variant."""
    label = suffix.upper()
    suffixes = (suffix, f"{suffix}x")
    return [
        tcr(
            f"{label} import/export keywords",
            [f"keyword.control.{name}.{ext}" for name in ("import", "export", "default", "from") for ext in suffixes],
            theme.syntax.keyword,
        ),
        tcr(
            f"{label} constructor calls",
            [f"new.expr.{ext} entity.name.function.{ext}" for ext in suffixes],
            theme.syntax.type,
        ),
    ]


class JavaScriptLang(BaseLanguage):
    @property
    @override
    def id(self) -> str:
        return "javascript"

    @override
    def textmate_rules(self, theme: Theme) -> list[TokenColorRule]:
        return script_rules(theme, "js")
