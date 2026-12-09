"""LanguageRegistry -- aggregates Language instances into final token structures.

Owns two cross-cutting concerns:
  - _output_tokens(): 4 terminal/output panel rules
  - _style_reset(): font-style reset (must be last)

Aggregation order for equally specific TextMate rules:
  1. BaseSyntax rules
  2. Per-language overrides (registration order)
  3. Output tokens
  4. Style reset (MUST be last)
"""

from theme_gen.core.font_style import FontStyle
from theme_gen.core.tcol import TCol
from theme_gen.lang.protocol import (
    Language,
    SemanticTokenColors,
    SemanticTokenSettings,
    SemanticTokenStyle,
    SemanticTokenValue,
    TokenColorRule,
    tcr,
)
from theme_gen.lang.semantic import GlobalSemanticTokens
from theme_gen.palette.theme import Theme


class LanguageRegistry:
    """Collects Language instances and builds aggregated token structures."""

    def __init__(self) -> None:
        self._languages: list[Language] = []

    def register(self, lang: Language) -> None:
        if any(registered.id == lang.id for registered in self._languages):
            raise ValueError(f"Duplicate language id: {lang.id}")
        self._languages.append(lang)

    def build_token_colors(self, theme: Theme) -> list[TokenColorRule]:
        """Aggregate TM rules: base -> per-lang -> output -> style reset."""
        rules: list[TokenColorRule] = []
        for lang in self._languages:
            rules.extend(lang.textmate_rules(theme))
        rules.extend(_output_tokens(theme))
        rules.extend(_style_reset())
        return rules

    def build_semantic_tokens(self, theme: Theme) -> SemanticTokenColors:
        """Merge global + per-language semantic tokens, serialized to hex/dict.

        Per-language overrides get ':language' suffix appended automatically.
        """
        result = _serialize_rules(GlobalSemanticTokens(theme.syntax).build())
        for lang in self._languages:
            result.update(_serialize_rules(lang.semantic_token_overrides(theme), suffix=f":{lang.id}"))

        return result


def _serialize_rules(rules: dict[str, SemanticTokenValue], *, suffix: str = "") -> SemanticTokenColors:
    result = {f"{selector}{suffix}": _serialize_value(value) for selector, value in rules.items()}
    for selector, value in rules.items():
        # A specific fontStyle resets every flag. Give deprecated tokens a more specific strike flag.
        if (
            isinstance(value, SemanticTokenStyle)
            and value.font_style is not None
            and "deprecated" not in selector.split(".")
        ):
            _ = result.setdefault(f"{selector}.deprecated{suffix}", {"strikethrough": True})
    return result


def _serialize_value(value: SemanticTokenValue) -> str | SemanticTokenSettings:
    if isinstance(value, TCol):
        if value.a != 1.0:
            raise ValueError("Semantic token foreground must be opaque")
        return value.hex
    return value.to_dict()


def _output_tokens(theme: Theme) -> list[TokenColorRule]:
    """Terminal and output panel log-level tokens."""
    e = theme.editor
    o = e.output
    return [
        tcr("Info token", "token.info-token", o.info),
        tcr("Warn token", "token.warn-token", o.warn),
        tcr("Error token", "token.error-token", o.error),
        tcr("Debug token", "token.debug-token", o.debug),
    ]


def _style_reset() -> list[TokenColorRule]:
    """Strip inherited font styles from broad scopes (must be last)."""
    return [
        tcr(
            "Reset font styles",
            [
                "entity.name.function",
                "entity.name.type",
                "entity.name.tag",
                "variable",
                "variable.parameter",
                "keyword",
                "storage",
                "storage.type",
                "storage.modifier",
                # Limit the string reset to code grammars so Markdown link titles inherit emphasis.
                "source string",
                "constant",
                "constant.numeric",
                "support",
                "support.function",
                "support.class",
                "support.type",
            ],
            style=FontStyle.NONE,
        ),
    ]
