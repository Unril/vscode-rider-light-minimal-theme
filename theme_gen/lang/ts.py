"""TypeScriptLang -- TypeScript/TSX TextMate overrides."""

from typing import override

from theme_gen.lang.js import script_rules
from theme_gen.lang.protocol import BaseLanguage, TokenColorRule, tcr
from theme_gen.palette.theme import Theme


class TypeScriptLang(BaseLanguage):
    @property
    @override
    def id(self) -> str:
        return "typescript"

    @override
    def textmate_rules(self, theme: Theme) -> list[TokenColorRule]:
        return [
            *script_rules(theme, "ts"),
            tcr(
                "TS type aliases in imports",
                ["variable.other.readwrite.alias.ts", "variable.other.readwrite.alias.tsx"],
                theme.syntax.type,
            ),
        ]
