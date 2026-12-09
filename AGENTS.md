# AGENTS.md

Repository guidance for coding agents. Read `package.json`, `pyproject.toml`, and the `justfile` for current versions, dependencies, and tool settings.

## Product

Rider Light Minimal is a light + dark color theme extension for VS Code, inspired by JetBrains Rider.

Published to the VS Code Marketplace and Open VSX as `NikolaiFedorov.vscode-rider-light-minimal-theme` by `publish.yml` (see [CI and release](#ci-and-release)). Earlier listings under a previous name were withdrawn after the owner of another product objected to its name appearing in the extension name and elsewhere. Do not add another product's name to the extension's name, display name, description, keywords, or docs. The existing references are deliberate: JetBrains Rider (the inspiration, also in the name) and the languages and tools the theme supports.

### Goals

- Consistent syntax colors across every supported language -- a class is always purple, a function always green, regardless of language
- WCAG AA contrast (4.5:1 minimum) for all syntax colors on the background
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

- `src/extension.js` adds the `.rlm-preview` wrapper and a `.rlm-table-scroll` container for each Markdown-rendered table while `rider-light-minimal.markdownPreview.enabled` is true. `src/markdown-preview.js` wraps raw HTML tables in the webview and adds a scroll cue and focus stop to overflowing tables. Changes must preserve the table element and its source-line metadata, a single preview wrapper during recursive rendering, and the original output when the setting is off.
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

- `.github/workflows/ci.yml` runs `just package` (every check, regeneration, and `vsce package`) on pushes and pull requests, then `git diff --exit-code`, so generated files that were not regenerated fail the build. It runs on `ubuntu-slim`, whose jobs are cut off at 15 minutes.
- `.github/workflows/publish.yml` runs when `package.json` changes on `master`. If the tag `v{version}` does not exist, it runs `just package`, publishes to Open VSX through trusted publishing and to the VS Code Marketplace through `azure/login` and `vsce publish --azure-credential`, then creates the tag and GitHub release. Open VSX matches the workflow file name and the `open-vsx` environment name, and the Entra app's federated credential matches the `vs-marketplace` environment name, so renaming any of them breaks publishing. `test_extension_contract.py` checks that `CHANGELOG.md` has a section for the current version, because the release notes come from it.
- Every action is pinned to a full commit SHA with its version in a trailing comment. `.github/dependabot.yml` keeps the actions, the `test/` npm packages, and the uv dependencies current.
- GitHub settings the workflows depend on: the `master` ruleset requires the check named `test` (the CI job id) on pull requests, so renaming that job blocks merges. Repository admins bypass the ruleset, so direct pushes to `master` still work. `v*` tags cannot be deleted or force-moved, and published releases are immutable: fix a bad release with a new version, not by replacing its `.vsix`.

### Other folders

- `examples/` -- sample sources for screenshots and visual checks, with `*.tokens.yaml` exports beside them
- [`examples/src/main/markdown/`](examples/src/main/markdown/) contains `generic.md` for edge cases, `preview.md` for an ordinary document, and `generic.html` for quick browser checks.
- `img/` -- screenshots and the extension icon
- `references/` -- local reference for VS Code theme colors, syntax scopes, and Markdown extension points
- `scripts_old/` -- legacy scripts that predate `theme_gen/`; gitignored and not part of the build. Do not edit, run, or add to them
- `work/` -- gitignored scratch space; throwaway scripts go in `work/scripts/`

## Workflows

Run from the repo root; `just` lists every recipe.

```bash
just gen  # Regenerate themes/*.json and styles/markdown-variables.css
just test  # Every check -- the gate after any change
just py-verify  # Python gate only: lint, type-check, tests
just js-test  # Extension behavior tests only
just fmt  # Format TOML, Python, and JS
just update  # Refresh the Python build backend, Python lockfile, and npm tools and lockfile, then run just package
uv run -m theme_gen.token_query FILE SNIPPET  # Query a .tokens.yaml export (or FILE --scope PATTERN)
```

Type checking fails only on diagnostics missing from `.basedpyright/baseline.json`. When a run pays off recorded debt, it shrinks the baseline; commit that diff.

### Check the Markdown preview locally

1. For a quick CSS check, open [`examples/src/main/markdown/generic.html`](examples/src/main/markdown/generic.html) in a browser and reload it after editing CSS. It loads the repository stylesheets directly and fetches the pinned VS Code base styles over the network. The HTML is a static export of [`generic.md`](examples/src/main/markdown/generic.md). Refresh the export when the sample or rendered markup changes.
2. To check the live renderer or extension integration, open the workspace root in VS Code and press `F5` to launch the Extension Development Host. Run **Preferences: Color Theme** and pick **Rider Light Minimal** or **Rider Light Minimal Dark**.
3. Open the built-in Markdown preview for `generic.md` to check wide tables, long code blocks, and nested task lists. Use [`preview.md`](examples/src/main/markdown/preview.md) to check an ordinary document. Use the live preview to verify keyboard scrolling, editor-to-preview scroll sync, and the preview setting toggle.

### Package

```bash
just package  # test + gen + vsce package -> vscode-rider-light-minimal-theme-{version}.vsix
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
