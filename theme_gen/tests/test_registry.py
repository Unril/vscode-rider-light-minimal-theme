"""Tests for LanguageRegistry and per-language classes."""

from collections.abc import Callable
from typing import override

import pytest

from theme_gen.core.tcol import TCol
from theme_gen.lang.base import BaseSyntax
from theme_gen.lang.js import JavaScriptLang
from theme_gen.lang.protocol import BaseLanguage, Language, SemanticTokenValue, TokenColorRule
from theme_gen.lang.registry import LanguageRegistry
from theme_gen.lang.semantic import GlobalSemanticTokens
from theme_gen.lang.ts import TypeScriptLang
from theme_gen.palette.theme import Theme
from theme_gen.pipeline import LANGUAGES


@pytest.fixture
def theme() -> Theme:
    return Theme.create()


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
    def test_returns_token_color_rules(self, lang_cls: Callable[[], Language], theme: Theme) -> None:
        rules = lang_cls().textmate_rules(theme)
        assert isinstance(rules, list)
        assert all(isinstance(r, TokenColorRule) for r in rules)

    @pytest.mark.parametrize("lang_cls", LANGUAGES)
    def test_inherits_base_language(self, lang_cls: Callable[[], Language]) -> None:
        assert isinstance(lang_cls(), BaseLanguage)

    def test_unique_ids(self) -> None:
        ids = [cls().id for cls in LANGUAGES]
        assert len(ids) == len(set(ids))

    def test_js_ts_both_have_import_export_rules(self, theme: Theme) -> None:
        js_names = {r.name for r in JavaScriptLang().textmate_rules(theme)}
        assert "JS import/export keywords" in js_names
        ts_names = {r.name for r in TypeScriptLang().textmate_rules(theme)}
        assert "TS import/export keywords" in ts_names


# ── LanguageRegistry ──


class TestLanguageRegistry:
    def test_build_token_colors_returns_list(self, full_registry: LanguageRegistry, theme: Theme) -> None:
        rules = full_registry.build_token_colors(theme)
        assert isinstance(rules, list)
        assert all(isinstance(r, TokenColorRule) for r in rules)

    def test_aggregation_order_output_before_reset(self, full_registry: LanguageRegistry, theme: Theme) -> None:
        rules = full_registry.build_token_colors(theme)
        names = [r.name for r in rules]
        info_idx = names.index("Info token")
        reset_idx = names.index("Reset font styles")
        assert info_idx < reset_idx

    def test_style_reset_is_last(self, full_registry: LanguageRegistry, theme: Theme) -> None:
        rules = full_registry.build_token_colors(theme)
        assert rules[-1].name == "Reset font styles"

    def test_string_style_reset_is_scoped_to_code_grammars(self, full_registry: LanguageRegistry, theme: Theme) -> None:
        reset = full_registry.build_token_colors(theme)[-1]
        assert "source string" in reset.scope
        assert "string" not in reset.scope

    def test_base_rules_come_first(self, full_registry: LanguageRegistry, theme: Theme) -> None:
        rules = full_registry.build_token_colors(theme)
        base_rules = BaseSyntax().textmate_rules(theme)
        assert rules[: len(base_rules)] == base_rules

    def test_rejects_duplicate_ids(self, full_registry: LanguageRegistry) -> None:
        with pytest.raises(ValueError, match="Duplicate language id: base"):
            full_registry.register(BaseSyntax())

    def test_one_registry_can_build_both_variants(self, full_registry: LanguageRegistry) -> None:
        for is_dark in (False, True):
            theme = Theme.create(is_dark=is_dark)
            tokens = full_registry.build_semantic_tokens(theme)
            assert tokens["keyword"] == theme.syntax.keyword.hex
            assert tokens["method:csharp"] == {"foreground": theme.syntax.function_decl.hex, "fontStyle": "bold"}

    def test_build_semantic_tokens_returns_dict(self, full_registry: LanguageRegistry, theme: Theme) -> None:
        tokens = full_registry.build_semantic_tokens(theme)
        assert isinstance(tokens, dict)
        assert len(tokens) >= _MIN_SEMANTIC_COUNT

    def test_semantic_values_are_serialized(self, full_registry: LanguageRegistry, theme: Theme) -> None:
        tokens = full_registry.build_semantic_tokens(theme)
        for key, val in tokens.items():
            assert isinstance(val, (str, dict)), f"{key}: {type(val)}"

    def test_deprecation_adds_strike_without_replacing_color_or_other_styles(
        self, full_registry: LanguageRegistry, theme: Theme
    ) -> None:
        tokens = full_registry.build_semantic_tokens(theme)
        assert tokens["*.deprecated"] == {"strikethrough": True}
        assert tokens["function.declaration.deprecated"] == {"strikethrough": True}
        assert tokens["method.deprecated:csharp"] == {"strikethrough": True}
        assert tokens["function.declaration"] == {"foreground": theme.syntax.function_decl.hex, "fontStyle": "bold"}

    def test_global_tokens_have_no_colon(self, full_registry: LanguageRegistry, theme: Theme) -> None:
        global_tokens = GlobalSemanticTokens(theme.syntax).build()
        sem = full_registry.build_semantic_tokens(theme)
        for key in global_tokens:
            assert key in sem
            assert ":" not in key

    def test_per_lang_overrides_get_suffix(self, theme: Theme) -> None:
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
        tokens = reg.build_semantic_tokens(theme)
        assert "parameter:fake" in tokens
        assert tokens["parameter:fake"] == TCol("#FF0000").hex

    def test_rejects_translucent_bare_semantic_color(self, theme: Theme) -> None:
        class TranslucentLanguage(BaseSyntax):
            @override
            def semantic_token_overrides(self, theme: Theme) -> dict[str, SemanticTokenValue]:
                return {"parameter": TCol("#FF000080")}

        reg = LanguageRegistry()
        reg.register(TranslucentLanguage())
        with pytest.raises(ValueError, match="must be opaque"):
            _ = reg.build_semantic_tokens(theme)
