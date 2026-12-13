"""Contracts between src/extension.js, package.json, .vscodeignore, CHANGELOG.md and the hand-written preview stylesheets.

Each value lives in two hand-maintained places, so a change in only one of them breaks the preview or the release without any error; these tests catch it instead.
"""

import json
import re
from pathlib import Path, PurePosixPath
from typing import TypedDict, cast

import pytest

from theme_gen.tests.css_rules import css_rules

_REPO_ROOT = Path(__file__).resolve().parents[2]
_GENERATED_STYLESHEET = "styles/markdown-variables.css"  # variables on body only; nothing to scope


class _Theme(TypedDict):
    path: str


# Functional form because the markdown keys contain dots.
_Contributes = TypedDict(
    "_Contributes",
    {
        "markdown.markdownItPlugins": bool,
        "markdown.previewStyles": list[str],
        "markdown.previewScripts": list[str],
        "themes": list[_Theme],
    },
)


class _Manifest(TypedDict):
    version: str
    main: str
    browser: str
    icon: str
    activationEvents: list[str]
    extensionDependencies: list[str]
    contributes: _Contributes


def _manifest() -> _Manifest:
    return cast("_Manifest", json.loads((_REPO_ROOT / "package.json").read_text(encoding="utf-8")))


def _extension_source() -> str:
    return (_REPO_ROOT / "src" / "extension.js").read_text(encoding="utf-8")


def _string_constant(source: str, name: str) -> str:
    match = re.search(rf"const {name} = '([^']*)';", source)
    assert match is not None, f"extension.js no longer declares `const {name} = '...';`"
    return match.group(1)


def _selectors(css: str) -> list[str]:
    return [rule.selector for rule in css_rules(css)]


def _files_the_manifest_references() -> list[str]:
    manifest = _manifest()
    contributes = manifest["contributes"]
    paths = [
        manifest["main"],
        manifest["browser"],
        manifest["icon"],
        *contributes["markdown.previewStyles"],
        *contributes["markdown.previewScripts"],
        *(theme["path"] for theme in contributes["themes"]),
    ]
    # main and browser name the same file; a duplicate would also be a duplicate parametrize id.
    return list(dict.fromkeys(PurePosixPath(path).as_posix() for path in paths))


def _hand_written_preview_stylesheets() -> list[str]:
    styles = (PurePosixPath(path).as_posix() for path in _manifest()["contributes"]["markdown.previewStyles"])
    return [path for path in styles if path != _GENERATED_STYLESHEET]


def _vscodeignore_reincludes() -> list[str]:
    lines = (_REPO_ROOT / ".vscodeignore").read_text(encoding="utf-8").splitlines()
    return [line.removeprefix("!") for line in map(str.strip, lines) if line.startswith("!")]


class TestPreviewWrapperClass:
    """The stylesheets apply only under the class extension.js wraps the preview in, which is what lets the setting switch them off."""

    @pytest.mark.parametrize("stylesheet", _hand_written_preview_stylesheets())
    def test_every_selector_is_scoped_to_the_wrapper_class(self, stylesheet: str) -> None:
        wrapper_class = _string_constant(_extension_source(), "PREVIEW_CLASS")
        rules = list(css_rules((_REPO_ROOT / stylesheet).read_text(encoding="utf-8")))
        assert rules, f"no rules parsed from {stylesheet}"
        assert [rule.selector for rule in rules if not rule.requires_wrapper(wrapper_class)] == []

    @pytest.mark.parametrize(
        ("selector", "requires_wrapper"),
        [
            (".rlm-preview", True),
            ("body.vscode-dark .rlm-preview:hover > table", True),
            (":where(body:not(.wordWrap)) .rlm-preview pre", True),
            (".rlm-preview td + td", True),
            (".rlm-preview/**/>a", True),
            (":not(.rlm-preview) p", False),
            (":is(.rlm-preview, .global) a", False),
            ('[title=".rlm-preview"] p', False),
            (".rlm-preview + p", False),
            (".rlm-preview:hover~p", False),
        ],
    )
    def test_requires_wrapper_checks_each_selector_path(self, selector: str, *, requires_wrapper: bool) -> None:
        # Exercise the token check inside a grouping at-rule and independently for each selector.
        _, rule = css_rules(f"@scope (body) {{ .rlm-preview, {selector} {{ color: red; }} }}")
        assert rule.requires_wrapper("rlm-preview") is requires_wrapper

    def test_nested_rules_cannot_be_silently_skipped(self) -> None:
        with pytest.raises(AssertionError, match="Nested CSS rule"):
            _ = list(css_rules(".rlm-preview { & + a { display: none; } }"))

    def test_table_scroll_class_has_a_preview_rule(self) -> None:
        source = _extension_source()
        preview = _string_constant(source, "PREVIEW_CLASS")
        scroller = _string_constant(source, "TABLE_SCROLL_CLASS")
        css = (_REPO_ROOT / "styles" / "markdown-preview.css").read_text(encoding="utf-8")
        assert f".{preview} .{scroller}" in _selectors(css)

    def test_preview_script_matches_renderer_and_stylesheet(self) -> None:
        renderer = _extension_source()
        preview_script = (_REPO_ROOT / "src" / "markdown-preview.js").read_text(encoding="utf-8")
        css = (_REPO_ROOT / "styles" / "markdown-preview.css").read_text(encoding="utf-8")
        for name in ("PREVIEW_CLASS", "TABLE_SCROLL_CLASS"):
            assert _string_constant(preview_script, name) == _string_constant(renderer, name)
        for name in ("TABLE_SCROLL_CLASS", "TABLE_OVERFLOW_CLASS", "TABLE_HINT_CLASS"):
            class_name = _string_constant(preview_script, name)
            assert re.search(rf"\.{re.escape(class_name)}(?![\w-])", css), class_name
        extra_width = _string_constant(preview_script, "EXTRA_WIDTH_VAR")
        assert f"var({extra_width}," in css


class TestManifestWiring:
    def test_registers_a_markdown_it_plugin(self) -> None:
        assert _manifest()["contributes"]["markdown.markdownItPlugins"] is True

    # This test and the next pin the 0.3.2 activation fix; why: AGENTS.md, Code layout > Extension > Activation.
    def test_declares_no_activation_events(self) -> None:
        assert _manifest()["activationEvents"] == []

    def test_depends_on_the_built_in_markdown_extension(self) -> None:
        assert "vscode.markdown-language-features" in _manifest()["extensionDependencies"]

    @pytest.mark.parametrize("path", _files_the_manifest_references())
    def test_referenced_file_exists(self, path: str) -> None:
        assert (_REPO_ROOT / path).is_file()

    @pytest.mark.parametrize("path", _files_the_manifest_references())
    def test_referenced_file_is_reincluded_by_the_vscodeignore_allowlist(self, path: str) -> None:
        # .vscodeignore starts with `**`, so a file ships only if a `!` pattern re-includes it.
        assert any(PurePosixPath(path).full_match(pattern) for pattern in _vscodeignore_reincludes())


class TestReleaseNotes:
    """The publish workflow (.github/workflows/publish.yml) cuts the release notes from the CHANGELOG.md section headed `## [<version>]`, so a version bump without that section would fail the release after merging."""

    def test_changelog_has_notes_for_the_manifest_version(self) -> None:
        version = _manifest()["version"]
        changelog = (_REPO_ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
        sections = re.split(r"^## (?=\[)", changelog, flags=re.MULTILINE)[1:]
        matching = [section for section in sections if section.startswith(f"[{version}]")]
        assert len(matching) == 1, f"Expected exactly one '## [{version}]' section in CHANGELOG.md"
        assert matching[0].partition("\n")[2].strip(), f"Add release notes under '## [{version}]' in CHANGELOG.md"
