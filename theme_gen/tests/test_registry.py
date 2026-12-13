"""Tests for LanguageRegistry and per-language classes."""

from collections.abc import Callable
from typing import override

import pytest

from theme_gen.core.tcol import TCol
from theme_gen.lang.base import BaseSyntax
from theme_gen.lang.css import CssLang
from theme_gen.lang.js import JavaScriptLang
from theme_gen.lang.protocol import BaseLanguage, Language, SemanticTokenValue, TokenColorRule
from theme_gen.lang.registry import LanguageRegistry
from theme_gen.lang.semantic import GlobalSemanticTokens
from theme_gen.lang.ts import TypeScriptLang
from theme_gen.palette.theme import Theme
from theme_gen.pipeline import LANGUAGES


@pytest.fixture
def full_registry() -> LanguageRegistry:
    reg = LanguageRegistry()
    for lang_cls in LANGUAGES:
        reg.register(lang_cls())
    return reg


# ── Per-language classes ──


_MIN_SEMANTIC_COUNT = 55


class TestPerLanguageClasses:
    @pytest.mark.parametrize("lang_cls", LANGUAGES)
    def test_has_id(self, lang_cls: Callable[[], Language]) -> None:
        lang = lang_cls()
        assert isinstance(lang.id, str)
        assert len(lang.id) > 0

    @pytest.mark.parametrize("lang_cls", LANGUAGES)
    def test_returns_token_color_rules(self, lang_cls: Callable[[], Language], light_theme: Theme) -> None:
        rules = lang_cls().textmate_rules(light_theme)
        assert isinstance(rules, list)
        assert all(isinstance(r, TokenColorRule) for r in rules)

    @pytest.mark.parametrize("lang_cls", LANGUAGES)
    def test_inherits_base_language(self, lang_cls: Callable[[], Language]) -> None:
        assert isinstance(lang_cls(), BaseLanguage)

    def test_unique_ids(self) -> None:
        ids = [cls().id for cls in LANGUAGES]
        assert len(ids) == len(set(ids))

    def test_css_properties_and_html_attributes_use_the_field_color(self, light_theme: Theme) -> None:
        (properties,) = (r for r in CssLang().textmate_rules(light_theme) if r.name == "CSS property names")
        (attributes,) = (r for r in BaseSyntax().textmate_rules(light_theme) if r.name == "Attribute names")
        assert properties.scope == (
            "support.type.property-name",
            "support.type.vendored.property-name",
            "source.css variable",
        )
        assert attributes.scope == "entity.other.attribute-name"
        assert properties.color == attributes.color == light_theme.syntax.field

    @pytest.mark.parametrize(
        ("lang", "label", "suffixes"),
        [(JavaScriptLang(), "JS", ("js", "jsx")), (TypeScriptLang(), "TS", ("ts", "tsx"))],
    )
    def test_js_ts_rule_order_scopes_and_colors(
        self, lang: Language, label: str, suffixes: tuple[str, str], light_theme: Theme
    ) -> None:
        imports, constructors, *remaining = lang.textmate_rules(light_theme)
        assert imports.name == f"{label} import/export keywords"
        assert imports.scope == tuple(
            f"keyword.control.{keyword}.{suffix}"
            for keyword in ("import", "export", "default", "from")
            for suffix in suffixes
        )
        assert imports.color == light_theme.syntax.keyword
        assert constructors.name == f"{label} constructor calls"
        assert constructors.scope == tuple(f"new.expr.{suffix} entity.name.function.{suffix}" for suffix in suffixes)
        assert constructors.color == light_theme.syntax.type
        if label == "TS":
            (aliases,) = remaining
            assert aliases.name == "TS type aliases in imports"
            assert aliases.scope == ("variable.other.readwrite.alias.ts", "variable.other.readwrite.alias.tsx")
            assert aliases.color == light_theme.syntax.type
        else:
            assert remaining == []


# ── LanguageRegistry ──


class TestLanguageRegistry:
    def test_sql_and_mermaid_scope_colors(self, full_registry: LanguageRegistry, theme_variant: Theme) -> None:
        colors = {
            scope: rule.color
            for rule in full_registry.build_token_colors(theme_variant)
            if rule.color is not None
            for scope in ((rule.scope,) if isinstance(rule.scope, str) else rule.scope)
        }
        for scope in ("storage.type.sql", "storage.type.mermaid"):
            assert colors[scope] == theme_variant.syntax.type, scope
        for scope in (
            "source.sql text.variable",
            "meta.embedded.block.sql text.variable",
            "source.mermaid variable",
            "meta.embedded.block.mermaid variable",
            "meta.embedded.mermaid variable",
            "entity.name.variable.field.mermaid",
        ):
            assert colors[scope] == theme_variant.syntax.field, scope

    def test_build_token_colors_returns_list(self, full_registry: LanguageRegistry, light_theme: Theme) -> None:
        rules = full_registry.build_token_colors(light_theme)
        assert isinstance(rules, list)
        assert all(isinstance(r, TokenColorRule) for r in rules)

    def test_aggregation_order_output_before_reset(self, full_registry: LanguageRegistry, light_theme: Theme) -> None:
        rules = full_registry.build_token_colors(light_theme)
        names = [r.name for r in rules]
        info_idx = names.index("Info token")
        reset_idx = names.index("Reset font styles")
        assert info_idx < reset_idx

    def test_style_reset_is_last(self, full_registry: LanguageRegistry, light_theme: Theme) -> None:
        rules = full_registry.build_token_colors(light_theme)
        assert rules[-1].name == "Reset font styles"

    def test_string_style_reset_is_scoped_to_code_grammars(
        self, full_registry: LanguageRegistry, light_theme: Theme
    ) -> None:
        reset = full_registry.build_token_colors(light_theme)[-1]
        assert "source string" in reset.scope
        assert "string" not in reset.scope

    def test_base_rules_come_first(self, full_registry: LanguageRegistry, light_theme: Theme) -> None:
        rules = full_registry.build_token_colors(light_theme)
        base_rules = BaseSyntax().textmate_rules(light_theme)
        assert rules[: len(base_rules)] == base_rules

    def test_rejects_duplicate_ids(self, full_registry: LanguageRegistry) -> None:
        with pytest.raises(ValueError, match="Duplicate language id: base"):
            full_registry.register(BaseSyntax())

    def test_one_registry_can_build_both_variants(
        self, full_registry: LanguageRegistry, light_theme: Theme, dark_theme: Theme
    ) -> None:
        for theme in (light_theme, dark_theme):
            tokens = full_registry.build_semantic_tokens(theme)
            assert tokens["keyword"] == theme.syntax.keyword.hex
            assert tokens["method:csharp"] == {"foreground": theme.syntax.function_decl.hex, "fontStyle": "bold"}

    def test_build_semantic_tokens_returns_dict(self, full_registry: LanguageRegistry, light_theme: Theme) -> None:
        tokens = full_registry.build_semantic_tokens(light_theme)
        assert isinstance(tokens, dict)
        assert len(tokens) >= _MIN_SEMANTIC_COUNT

    def test_semantic_values_are_serialized(self, full_registry: LanguageRegistry, light_theme: Theme) -> None:
        tokens = full_registry.build_semantic_tokens(light_theme)
        for key, val in tokens.items():
            assert isinstance(val, (str, dict)), f"{key}: {type(val)}"

    def test_deprecation_adds_strike_without_replacing_color_or_other_styles(
        self, full_registry: LanguageRegistry, light_theme: Theme
    ) -> None:
        tokens = full_registry.build_semantic_tokens(light_theme)
        assert tokens["*.deprecated"] == {"strikethrough": True}
        assert tokens["function.declaration.deprecated"] == {"strikethrough": True}
        assert tokens["method.deprecated:csharp"] == {"strikethrough": True}
        assert tokens["function.declaration"] == {
            "foreground": light_theme.syntax.function_decl.hex,
            "fontStyle": "bold",
        }

    def test_global_tokens_have_no_colon(self, full_registry: LanguageRegistry, light_theme: Theme) -> None:
        global_tokens = GlobalSemanticTokens(light_theme.syntax).build()
        sem = full_registry.build_semantic_tokens(light_theme)
        for key in global_tokens:
            assert key in sem
            assert ":" not in key

    def test_per_lang_overrides_get_suffix(self, light_theme: Theme) -> None:
        """If a language provides overrides, they get :language suffix."""

        class FakeLang(BaseLanguage):
            @property
            @override
            def id(self) -> str:
                return "fake"

            @override
            def textmate_rules(self, theme: Theme) -> list[TokenColorRule]:
                return []

            @override
            def semantic_token_overrides(self, theme: Theme) -> dict[str, SemanticTokenValue]:
                return {"parameter": TCol("#FF0000")}

        reg = LanguageRegistry()
        reg.register(FakeLang())
        tokens = reg.build_semantic_tokens(light_theme)
        assert "parameter:fake" in tokens
        assert tokens["parameter:fake"] == TCol("#FF0000").hex

    def test_rejects_language_qualified_overrides(self, light_theme: Theme) -> None:
        class QualifiedLanguage(BaseSyntax):
            @override
            def semantic_token_overrides(self, theme: Theme) -> dict[str, SemanticTokenValue]:
                return {"method:java": theme.syntax.function}

        reg = LanguageRegistry()
        reg.register(QualifiedLanguage())
        with pytest.raises(ValueError, match="method:java"):
            _ = reg.build_semantic_tokens(light_theme)

    def test_rejects_translucent_bare_semantic_color(self, light_theme: Theme) -> None:
        class TranslucentLanguage(BaseSyntax):
            @override
            def semantic_token_overrides(self, theme: Theme) -> dict[str, SemanticTokenValue]:
                return {"parameter": TCol("#FF000080")}

        reg = LanguageRegistry()
        reg.register(TranslucentLanguage())
        with pytest.raises(ValueError, match="must be opaque"):
            _ = reg.build_semantic_tokens(light_theme)
