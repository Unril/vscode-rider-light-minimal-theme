# AGENTS.md

Repository guidance for coding agents. Read `package.json`, `pyproject.toml`, and the `justfile` for current versions, dependencies, and tool settings.

## Product

Rider Light Minimal is a light + dark color theme extension for VS Code, inspired by JetBrains Rider.

Published to the VS Code Marketplace and Open VSX as `NikolaiFedorov.vscode-rider-light-minimal-theme` by `publish.yml` (see [CI and release](#ci-and-release)). Earlier listings under a previous name were withdrawn after the owner of another product objected to its name appearing in the extension name and elsewhere. Do not add another product's name to the extension's name, display name, description, keywords, or docs. The existing references are deliberate: JetBrains Rider (the inspiration, also in the name) and the languages and tools the theme supports.

### Goals

- Consistent syntax colors across every supported language -- a class is always purple, a function always green, regardless of language
- Keep syntax contrast at the WCAG AA minimum of 4.5∶1 or higher, including on selections and stacked Peek highlights. The dark theme also caps syntax and bracket contrast at 8.6∶1 on the editor background, with explicit plain-text exceptions in [test_theme.py](theme_gen/tests/test_theme.py).
- Dedicated semantic highlighting scopes for Kotlin LSP, Roslyn (C#), and basedpyright
- Full UI coverage (editor, terminal, debug, testing, VCS, and more), plus a 16-color ANSI palette at perceptually uniform lightness
- Themed markdown preview (colored headings, highlighted code blocks, styled tables, lists, blockquotes)

### Syntax palette (fixed roles)

| Role | Color |
| --- | --- |
| Functions | Green |
| Types / Classes | Purple |
| Keywords | Blue |
| Fields / Properties | Teal |
| Strings | Brown |
| Numbers | Magenta |
| Comments | Muted green |
| Metadata / Annotations | Olive |

## Code layout

### Extension

- `src/extension.js` adds the `.rlm-preview` wrapper and a `.rlm-table-scroll` container for each Markdown-rendered table while `rider-light-minimal.markdownPreview.enabled` is true. `src/markdown-preview.js` wraps raw HTML tables in the webview and adds a scroll cue and focus stop to overflowing tables. It also groups highlighted diff lines inside `code` so they share a width while the native copy button stays in place. Changes must preserve source-line metadata, table and code elements, a single preview wrapper during recursive rendering, and the original output when the setting is off.
- Activation: empty `activationEvents` plus `extensionDependencies: ["vscode.markdown-language-features"]`. Together they are the 0.3.2 fix for a `.vsix` install missing the plugin, so keep both and do not add `onLanguage:markdown`, the setting that fix removed. The extension needs no activation event of its own because VS Code's markdown extension activates every extension that contributes `markdown.markdownItPlugins` and calls its `extendMarkdownIt`. `test_extension_contract.py` pins both halves.
- `.vscodeignore` is an allowlist (`**`, then `!` patterns): a new file the extension needs ships only once a `!` pattern re-includes it.

### Theme generator (`theme_gen/`)

`theme_gen/` is the source of truth for every theme color. It is a flat-layout package installed editable into the root `.venv/`, so `theme_gen.*` imports resolve the same way for basedpyright, pytest, and the CLI. `uv sync` builds the full environment because `dev` and `test` are default groups.

- `pipeline.py` -- `serialize_theme()` builds the VS Code document. `build_theme_document()` creates a variant for callers that only need JSON. The CLI shares its two `Theme` objects between the JSON and CSS emitters.
- `core/tcol.py` -- `TCol`, the OKLCH color type
- `palette/` -- per-variant colors: `Palette`, `SyntaxPalette`, `EditorPalette`, composed by `Theme`
- `lang/` contains the language rules and the shared semantic rules in `semantic.py`. `registry.py` merges them using the same theme variant and rejects duplicate language IDs.
- `ui/` -- one `UISection` per UI area, merged by `composer.py`, which rejects duplicate keys
- `css/markdown_variables.py` -- emits `styles/markdown-variables.css`
- `token_query.py` -- CLI that queries the `*.tokens.yaml` exports in `examples/`

### Tests

- `theme_gen/tests/` (pytest): generator behavior, snapshots in `fixtures/`, and contracts for the shipped scripts, manifest, package allowlist, and preview CSS.
- `test/extension.test.js` runs `src/extension.js` with a fake `vscode` module and real markdown-it. `test/markdown-preview.test.js` runs the webview script with a DOM fixture. Both run under `just js-test`. Node dev dependencies live under `test/`, outside the packaged `src/` directory.

### CI and release

- [CI](.github/workflows/ci.yml) runs on pushes to `master` and on pull requests. The `test` job has a 12-minute timeout on `ubuntu-slim`. Both CI and publishing run `just package` with `UV_LOCKED=1`, then `git diff --exit-code` to catch stale generated files or baseline changes.
- [Publishing](.github/workflows/publish.yml) runs when a push to `master` changes `package.json` or when triggered manually from `master`. An existing `v{version}` tag skips publication. Both registries receive the same VSIX before the workflow creates the tag and GitHub release. Release notes come from the matching `CHANGELOG.md` section checked by `test_extension_contract.py`.
- Keep the `publish.yml` filename and the `open-vsx` environment name for Open VSX trusted publishing. The Entra app's federated credential for Marketplace publishing depends on the `vs-marketplace` environment name.
- Every action is pinned to a full commit SHA with its version in a trailing comment. `.github/dependabot.yml` keeps the actions, the `test/` npm packages, and the uv dependencies current.
- GitHub settings the workflows depend on: the `master` ruleset requires the check named `test` (the CI job id) on pull requests, so renaming that job blocks merges. Repository admins bypass the ruleset, so direct pushes to `master` still work. `v*` tags cannot be deleted or force-moved, and published releases are immutable: fix a bad release with a new version, not by replacing its `.vsix`.

### Other folders

- `examples/` contains syntax samples for screenshots and visual checks. The optional [Gradle build](examples/build.gradle.kts) uses JDK 27 and targets JVM 26 for both Kotlin and Java. It runs separately from `just test`.
- [`examples/src/main/markdown/`](examples/src/main/markdown/) contains `generic.md` for edge cases, `preview.md` for an ordinary document, `layout.md` for narrow-pane and code block checks, and `generic.html` for quick browser checks.
- `img/` -- screenshots and the extension icon
- `references/` contains the [VS Code theme reference](references/vscode-theme-docs.md) and [ColorAide reference](references/coloraide-docs.md).
- `scripts_old/` -- legacy scripts that predate `theme_gen/`; gitignored and not part of the build. Do not edit, run, or add to them
- `work/` is gitignored. Put throwaway scripts in `work/scripts/` and completed reviews with their evidence in dated folders under `work/archive/`. Update the archive index and relative links when moving reports.

## Workflows

Run from the repo root. Use `just` to list recipes and `uv sync` to set up the Python environment.

```bash
just gen  # Regenerate themes/*.json and styles/markdown-variables.css
just test  # Every check -- the gate after any change
just py-verify  # Python gate only: lint, type-check, tests
just js-test  # Extension behavior tests only
just fmt  # Format TOML, Python, and JS
just update  # Refresh the Python build backend, uv lockfile, npm tools and npm lockfile
```

After `just update`, review the dependency changes and run `just package` separately. If basedpyright removes resolved diagnostics from `.basedpyright/baseline.json`, include that diff with the fix.

### Check syntax samples

Use the scopes VS Code actually emits. Editor highlighting comes from TextMate and semantic tokens. Markdown preview code fences use the host highlighter. Keep language recognition in the host and style the resulting spans in `styles/markdown-highlight.css`.

When editing a sample with a matching `*.tokens.yaml`, ask the user at the end to re-export that file from VS Code. Name the exact path. [The export test](theme_gen/tests/test_token_query.py) checks line counts, source text and UTF-16 spans, so even whitespace changes can invalidate an export.

```bash
uv run -m theme_gen.token_query FILE SNIPPET  # Search source lines in a .tokens.yaml export
uv run -m theme_gen.token_query FILE --scope PATTERN  # Search the most specific TextMate scope
just py-test -k test_export_tracks_source_text_and_utf16_spans  # Check all exports
```

### Check the Markdown preview locally

1. For a quick CSS check, open [`generic.html`](examples/src/main/markdown/generic.html) in a browser and reload after edits. It loads local styles and `src/markdown-preview.js` directly. The pinned VS Code base styles and Mermaid renderer need network access. Keep the theme switch and host emulation in the HTML file. The stylesheets in `styles/` target the native preview exclusively. Refresh the mirror when [`generic.md`](examples/src/main/markdown/generic.md) or the rendered markup changes.
2. To check the live renderer or extension integration, open the workspace root in VS Code and press `F5` to launch the Extension Development Host. Run **Preferences: Color Theme** and pick **Rider Light Minimal** or **Rider Light Minimal Dark**.
3. Open the built-in Markdown preview for `generic.md` to check wide tables, long code blocks, and nested task lists. Use [`layout.md`](examples/src/main/markdown/layout.md) to check numbered lists, links, diffs and the copy button with word wrap on and off.
4. Use [`preview.md`](examples/src/main/markdown/preview.md) for ordinary prose. Verify keyboard scrolling, editor-to-preview scroll sync and the preview setting toggle in the live preview.

### Package

```bash
just package  # test + gen + vsce package -> vscode-rider-light-minimal-theme-{version}.vsix
just install  # Build and force-install the VSIX in local VS Code using the code CLI
just remove   # Uninstall the extension from local VS Code
```

`publish.yml` cuts releases. Release steps (version bump, CHANGELOG entry) and the one-time setup per registry (Open VSX: the first upload and the trusted publisher; Marketplace: the Entra app registration) are in [CONTRIBUTING.md](CONTRIBUTING.md#publishing).

## Conventions

- `themes/*.json` and `styles/markdown-variables.css` are always regenerated by `just gen`. Never edit these files by hand -- change the Python source, regenerate, commit both.
- Docstrings are written for LLM readers that search with `rg`: one paragraph is one line, never hand-wrapped; code stays at 120. The line limit is 256 columns including indentation -- docformatter wraps a longer paragraph mid-sentence, so split it into separate paragraphs (blank line between) at a sentence boundary instead. `just fmt` reflows plain-prose docstrings, but leaves docstrings it reads as lists, tables, or indented blocks alone -- write those paragraphs on one line by hand.
- All color values flow through `TCol` (OKLCH). Never hardcode hex strings in generator code; derive from `Palette` or `SyntaxPalette`.
- Each language module in `theme_gen/lang/` implements `BaseLanguage` (TextMate rules) and optionally overrides `semantic_token_overrides`.
- Each UI section in `theme_gen/ui/` implements the `UISection` protocol: `build(theme) -> dict[str, TCol]`.
- Derive variant-specific colors in `theme_gen/palette/`. UI sections and the CSS emitter consume ready-made fields such as `palette.git_added`, `editor.ansi`, and `syntax.hue_shifted_quote`.
- Hand-written preview CSS scopes every selector under `.rlm-preview`, so turning the setting off removes the styling. Theme-kind classes go on `body` (`body.vscode-dark .rlm-preview ...`). VS Code also gives high contrast light the `vscode-high-contrast` class, so dark rules use `body.vscode-high-contrast:not(.vscode-high-contrast-light)`. `test_extension_contract.py` enforces the `.rlm-preview` scoping; `test_css.py` enforces the `body` and high contrast rules.
- Tests include a snapshot test (`test_snapshot.py`) against `theme_gen/tests/fixtures/`. After an intentional output change: `just gen`, review the `themes/` diff, then copy `themes/Rider Light Minimal-color-theme.json` to `theme_gen/tests/fixtures/rider-light-minimal.snapshot.json` and `themes/Rider Light Minimal Dark-color-theme.json` to `theme_gen/tests/fixtures/rider-light-minimal-dark.snapshot.json`.
