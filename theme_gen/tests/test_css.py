"""Tests for CSS generation (markdown preview variables)."""

import re
from collections import defaultdict
from pathlib import Path

import pytest

from theme_gen.core.tcol import TCol
from theme_gen.css.markdown_variables import build_css
from theme_gen.tests.css_rules import css_rules

_HEX_RE = re.compile(r"#[0-9A-Fa-f]{6}(?:[0-9A-Fa-f]{2})?")
_EXPECTED_VAR_COUNT = 31
_VARIANT_COUNT = 2  # light and dark; high contrast reuses them
_AA_CONTRAST = 4.5
_STYLES_DIR = Path(__file__).resolve().parents[2] / "styles"
_REFERENCE_RE = re.compile(r"var\((--rlm-[\w-]+)")
# The body classes VS Code's webview sets per theme kind (src/vs/workbench/contrib/webview/browser/pre/index.html).
# High contrast light also gets vscode-high-contrast, for backwards compatibility.
_BODY_CLASSES_BY_THEME_KIND = {
    "light": frozenset({"vscode-light"}),
    "dark": frozenset({"vscode-dark"}),
    "high-contrast": frozenset({"vscode-high-contrast"}),
    "high-contrast-light": frozenset({"vscode-high-contrast-light", "vscode-high-contrast"}),
}
_BODY_SELECTOR_RE = re.compile(r"body((?:\.[\w-]+)+)((?::not\(\.[\w-]+\))*)")
_THEME_KIND_CLASS_RE = re.compile(r"\.vscode-(?:light|dark|high-contrast)")
_CLASS_RE = re.compile(r"\.([\w-]+)")


def _hand_written_css() -> str:
    return "".join(
        (_STYLES_DIR / name).read_text(encoding="utf-8") for name in ("markdown-preview.css", "markdown-highlight.css")
    )


def _declarations_by_selector(css: str, context: tuple[str, ...] = ()) -> dict[str, dict[str, str]]:
    result: dict[str, dict[str, str]] = {}
    for rule in css_rules(css):
        if rule.context == context:
            result.setdefault(rule.selector, {}).update(rule.declarations)
    return result


def test_repeated_selectors_keep_properties_and_media_context() -> None:
    selector = ":is(.x, :not(.a,.b), .c)"
    css = f"{selector}, .y {{ color: red; }} .y {{ margin: 0; }} .y {{ color: green; }} @media print {{ .y {{ color: black; }} }}"
    assert _declarations_by_selector(css) == {selector: {"color": "red"}, ".y": {"color": "green", "margin": "0"}}
    assert _declarations_by_selector(css, ("@media print",)) == {".y": {"color": "black"}}


def _body_selector_matches(selector: str, body_classes: frozenset[str]) -> bool:
    """Whether a `body.a.b:not(.c)` selector matches a body carrying these classes; any other shape fails the test."""
    match = _BODY_SELECTOR_RE.fullmatch(selector)
    assert match is not None, f"unsupported body selector: {selector!r}"
    required = {m.group(1) for m in _CLASS_RE.finditer(match.group(1))}
    excluded = {m.group(1) for m in _CLASS_RE.finditer(match.group(2))}
    return required <= body_classes and not excluded & body_classes


class TestBuildCss:
    @pytest.mark.parametrize("kind", ["light", "dark"])
    def test_variant_has_expected_variables(self, kind: str) -> None:
        variables = _declarations_by_selector(build_css())[f"body.vscode-{kind}"]
        assert len(variables) == _EXPECTED_VAR_COUNT
        assert all(_HEX_RE.fullmatch(value) for value in variables.values())

    def test_both_variants_define_same_variable_names(self) -> None:
        definitions = _declarations_by_selector(build_css())
        assert definitions["body.vscode-light"].keys() == definitions["body.vscode-dark"].keys()

    def test_contains_both_variants(self) -> None:
        css = build_css()
        assert "body.vscode-light" in css
        assert "body.vscode-dark" in css

    def test_contains_header_comment(self) -> None:
        css = build_css()
        assert "Do not edit by hand" in css

    def test_light_and_dark_have_different_values(self) -> None:
        definitions = _declarations_by_selector(build_css())
        assert definitions["body.vscode-light"] != definitions["body.vscode-dark"]

    @pytest.mark.parametrize("kind", ["light", "dark"])
    def test_inline_table_code_contrasts_with_both_row_backgrounds(self, kind: str) -> None:
        variables = _declarations_by_selector(build_css())[f"body.vscode-{kind}"]
        code = TCol(variables["--rlm-table-code"])
        for background in ("--rlm-code-bg", "--rlm-panel"):
            assert code.contrast(TCol(variables[background])) >= _AA_CONTRAST


class TestShippedStylesheet:
    """markdown-variables.css ships in the .vsix, so it carries only what the hand-written styles use, once."""

    def test_highlighted_literals_use_the_keyword_color(self) -> None:
        styles = _declarations_by_selector(_hand_written_css())
        assert styles[".rlm-preview .hljs-literal"]["color"] == "var(--rlm-keyword)"
        assert styles[".rlm-preview .hljs-number"]["color"] == "var(--rlm-number)"

    def test_every_generated_variable_is_used_by_a_stylesheet(self) -> None:
        defined = set(_declarations_by_selector(build_css())["body.vscode-light"])
        used = set(_REFERENCE_RE.findall(_hand_written_css()))
        assert defined - used == set(), f"unused variables shipped in the .vsix: {sorted(defined - used)}"

    def test_every_variable_a_stylesheet_uses_is_generated(self) -> None:
        defined = set(_declarations_by_selector(build_css())["body.vscode-light"])
        used = set(_REFERENCE_RE.findall(_hand_written_css()))
        assert used - defined == set(), f"variables used but never defined: {sorted(used - defined)}"

    def test_each_variable_is_declared_once_per_variant(self) -> None:
        css = build_css()
        for name in _declarations_by_selector(css)["body.vscode-light"]:
            assert len(re.findall(rf"^\s+{name}:", css, flags=re.MULTILINE)) == _VARIANT_COUNT, name


class TestThemeKinds:
    """Each theme kind's body classes must select exactly one variant; with two, the later rule silently wins."""

    @pytest.mark.parametrize(
        ("theme_kind", "variant_selector"),
        [
            ("light", "body.vscode-light"),
            ("dark", "body.vscode-dark"),
            ("high-contrast", "body.vscode-dark"),
            ("high-contrast-light", "body.vscode-light"),
        ],
    )
    def test_theme_kind_gets_exactly_its_variant_variables(self, theme_kind: str, variant_selector: str) -> None:
        by_selector = _declarations_by_selector(build_css())
        body_classes = _BODY_CLASSES_BY_THEME_KIND[theme_kind]
        matched = [rules for selector, rules in by_selector.items() if _body_selector_matches(selector, body_classes)]
        assert matched == [by_selector[variant_selector]]

    def test_hand_written_rules_put_theme_kind_classes_on_body(self) -> None:
        # The variant check below only sees body-qualified selectors; a bare `.vscode-high-contrast ...` would dodge it.
        selectors = _declarations_by_selector(_hand_written_css())
        assert [s for s in selectors if _THEME_KIND_CLASS_RE.search(s) and not s.startswith("body.")] == []

    @pytest.mark.parametrize("theme_kind", _BODY_CLASSES_BY_THEME_KIND)
    def test_theme_kind_matches_one_variant_of_each_hand_written_rule(self, theme_kind: str) -> None:
        variants_by_rule: defaultdict[str, list[str]] = defaultdict(list)
        for selector in _declarations_by_selector(_hand_written_css()):
            body, _, rest = selector.partition(" ")
            if body.startswith("body"):
                variants_by_rule[rest].append(body)
        assert variants_by_rule, "no variant-specific rules parsed; drop this test if they were removed on purpose"
        body_classes = _BODY_CLASSES_BY_THEME_KIND[theme_kind]
        # Zero matches means the kind lost the rule (e.g. a deleted variant line); two means the later one silently wins.
        mismatches = {
            rule: matched
            for rule, bodies in variants_by_rule.items()
            if len(matched := [body for body in bodies if _body_selector_matches(body, body_classes)]) != 1
        }
        assert mismatches == {}
