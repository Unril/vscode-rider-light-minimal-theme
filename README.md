# Rider Light Minimal

[![CI](https://github.com/Unril/vscode-rider-light-minimal-theme/actions/workflows/ci.yml/badge.svg?branch=master)][ci] [![VS Code Marketplace](https://img.shields.io/badge/VS_Code_Marketplace-install-007ACC)][marketplace] [![Open VSX](https://img.shields.io/open-vsx/v/NikolaiFedorov/vscode-rider-light-minimal-theme)][open-vsx] [![License: MIT](https://img.shields.io/github/license/Unril/vscode-rider-light-minimal-theme)][license]

<img src="https://raw.githubusercontent.com/Unril/vscode-rider-light-minimal-theme/master/img/social_preview.jpg" alt="Rider Light Minimal showing the same Python dataclass in the light and dark themes" width="960">

Light and dark color themes for VS Code, inspired by JetBrains Rider.

A class is always purple, a function is always green, a keyword is always blue -- regardless of whether you're in Kotlin, Java, TypeScript, or Python. Includes a themed markdown preview with colored headings, syntax-highlighted code blocks, and styled tables.

The theme supports semantic highlighting from Kotlin LSP, Roslyn for C#, and basedpyright for Python. Markdown code blocks use the same palette through [highlight.js](https://highlightjs.org).

<a href="https://raw.githubusercontent.com/Unril/vscode-rider-light-minimal-theme/master/img/ui.png"><img src="https://raw.githubusercontent.com/Unril/vscode-rider-light-minimal-theme/master/img/ui.png" alt="Light theme UI" width="960"></a>

<a href="https://raw.githubusercontent.com/Unril/vscode-rider-light-minimal-theme/master/img/ui_dark.png"><img src="https://raw.githubusercontent.com/Unril/vscode-rider-light-minimal-theme/master/img/ui_dark.png" alt="Dark theme UI" width="960"></a>

Kotlin with semantic highlighting from [Kotlin LSP][kotlin-lsp]:

<a href="https://raw.githubusercontent.com/Unril/vscode-rider-light-minimal-theme/master/img/large_kt.png"><img src="https://raw.githubusercontent.com/Unril/vscode-rider-light-minimal-theme/master/img/large_kt.png" alt="Kotlin highlighting (light)" width="960"></a>

<a href="https://raw.githubusercontent.com/Unril/vscode-rider-light-minimal-theme/master/img/large_kt_dark.png"><img src="https://raw.githubusercontent.com/Unril/vscode-rider-light-minimal-theme/master/img/large_kt_dark.png" alt="Kotlin highlighting (dark)" width="960"></a>

Python with semantic highlighting from [basedpyright][basedpyright]:

<a href="https://raw.githubusercontent.com/Unril/vscode-rider-light-minimal-theme/master/img/large_py.png"><img src="https://raw.githubusercontent.com/Unril/vscode-rider-light-minimal-theme/master/img/large_py.png" alt="Python highlighting (light)" width="960"></a>

<a href="https://raw.githubusercontent.com/Unril/vscode-rider-light-minimal-theme/master/img/large_py_dark.png"><img src="https://raw.githubusercontent.com/Unril/vscode-rider-light-minimal-theme/master/img/large_py_dark.png" alt="Python highlighting (dark)" width="960"></a>

## Markdown Preview

Markdown headings scale with the preview font size. Nested lists and blockquotes use color to distinguish levels. Wide tables can extend into the margins. If a table still needs more room, use Tab to focus it and the arrow keys to scroll it horizontally.

Colored headings, syntax-highlighted code blocks, and endpoint table:

<a href="https://raw.githubusercontent.com/Unril/vscode-rider-light-minimal-theme/master/img/preview/light-top.png"><img src="https://raw.githubusercontent.com/Unril/vscode-rider-light-minimal-theme/master/img/preview/light-top.png" alt="Markdown preview (light, top)" width="960"></a>

<a href="https://raw.githubusercontent.com/Unril/vscode-rider-light-minimal-theme/master/img/preview/dark-top.png"><img src="https://raw.githubusercontent.com/Unril/vscode-rider-light-minimal-theme/master/img/preview/dark-top.png" alt="Markdown preview (dark, top)" width="960"></a>

Nested lists with colored markers, styled blockquotes, and depth-adapted coloring:

<a href="https://raw.githubusercontent.com/Unril/vscode-rider-light-minimal-theme/master/img/preview/light-bottom.png"><img src="https://raw.githubusercontent.com/Unril/vscode-rider-light-minimal-theme/master/img/preview/light-bottom.png" alt="Markdown preview (light, bottom)" width="960"></a>

<a href="https://raw.githubusercontent.com/Unril/vscode-rider-light-minimal-theme/master/img/preview/dark-bottom.png"><img src="https://raw.githubusercontent.com/Unril/vscode-rider-light-minimal-theme/master/img/preview/dark-bottom.png" alt="Markdown preview (dark, bottom)" width="960"></a>

| More Markdown examples | Light | Dark |
| --- | --- | --- |
| Wide table with a local scrollbar | [Light table](https://raw.githubusercontent.com/Unril/vscode-rider-light-minimal-theme/master/img/preview/light-wide-table.png) | [Dark table](https://raw.githubusercontent.com/Unril/vscode-rider-light-minimal-theme/master/img/preview/dark-wide-table.png) |
| Full HTML preview with headings, code, tables, and task lists | [Light preview](https://raw.githubusercontent.com/Unril/vscode-rider-light-minimal-theme/master/img/preview/light-generic.png) | [Dark preview](https://raw.githubusercontent.com/Unril/vscode-rider-light-minimal-theme/master/img/preview/dark-generic.png) |

## Features

- Light and dark variants with the same syntax hues
- Consistent colors across Kotlin, C#, Java, TypeScript, JavaScript, Python, Markdown, YAML, JSON, HTML, and CSS
- 17 syntax roles from an OKLCH harmony wheel, all passing WCAG AA (4.5:1)
- 600+ UI colors covering editor, terminal, debug, testing, VCS, and more
- Themed markdown preview with colored headings, code blocks, tables, blockquotes, and lists
- Python-based generator for easy customization

## Syntax Palette

| Role | Light | Dark |
| --- | --- | --- |
| Functions | ![#007460](https://placehold.co/15x15/007460/007460.png) `#007460` | ![#49B097](https://placehold.co/15x15/49B097/49B097.png) `#49B097` |
| Types / Classes | ![#7922A7](https://placehold.co/15x15/7922A7/7922A7.png) `#7922A7` | ![#D190FF](https://placehold.co/15x15/D190FF/D190FF.png) `#D190FF` |
| Keywords | ![#2F5CDB](https://placehold.co/15x15/2F5CDB/2F5CDB.png) `#2F5CDB` | ![#719CFF](https://placehold.co/15x15/719CFF/719CFF.png) `#719CFF` |
| Fields / Properties | ![#007089](https://placehold.co/15x15/007089/007089.png) `#007089` | ![#45ABC8](https://placehold.co/15x15/45ABC8/45ABC8.png) `#45ABC8` |
| Strings | ![#905845](https://placehold.co/15x15/905845/905845.png) `#905845` | ![#C69381](https://placehold.co/15x15/C69381/C69381.png) `#C69381` |
| Numbers | ![#AF3B71](https://placehold.co/15x15/AF3B71/AF3B71.png) `#AF3B71` | ![#E67EA8](https://placehold.co/15x15/E67EA8/E67EA8.png) `#E67EA8` |
| Comments | ![#4C711B](https://placehold.co/15x15/4C711B/4C711B.png) `#4C711B` | ![#88A964](https://placehold.co/15x15/88A964/88A964.png) `#88A964` |
| Metadata / Annotations | ![#836100](https://placehold.co/15x15/836100/836100.png) `#836100` | ![#BD9A50](https://placehold.co/15x15/BD9A50/BD9A50.png) `#BD9A50` |

## Screenshots

### Light

- [Kotlin](https://raw.githubusercontent.com/Unril/vscode-rider-light-minimal-theme/master/img/code/kt.png)
- [C#](https://raw.githubusercontent.com/Unril/vscode-rider-light-minimal-theme/master/img/code/cs.png)
- [Java](https://raw.githubusercontent.com/Unril/vscode-rider-light-minimal-theme/master/img/code/java.png)
- [TypeScript](https://raw.githubusercontent.com/Unril/vscode-rider-light-minimal-theme/master/img/code/ts.png)
- [JavaScript](https://raw.githubusercontent.com/Unril/vscode-rider-light-minimal-theme/master/img/code/js.png)
- [Python](https://raw.githubusercontent.com/Unril/vscode-rider-light-minimal-theme/master/img/code/py.png)
- [Markdown](https://raw.githubusercontent.com/Unril/vscode-rider-light-minimal-theme/master/img/code/md.png)
- [YAML](https://raw.githubusercontent.com/Unril/vscode-rider-light-minimal-theme/master/img/code/yaml.png)
- [JSON](https://raw.githubusercontent.com/Unril/vscode-rider-light-minimal-theme/master/img/code/json.png)
- [HTML](https://raw.githubusercontent.com/Unril/vscode-rider-light-minimal-theme/master/img/code/html.png)
- [CSS](https://raw.githubusercontent.com/Unril/vscode-rider-light-minimal-theme/master/img/code/css.png)

### Dark

- [Kotlin](https://raw.githubusercontent.com/Unril/vscode-rider-light-minimal-theme/master/img/code_dark/kt.png)
- [C#](https://raw.githubusercontent.com/Unril/vscode-rider-light-minimal-theme/master/img/code_dark/cs.png)
- [Java](https://raw.githubusercontent.com/Unril/vscode-rider-light-minimal-theme/master/img/code_dark/java.png)
- [TypeScript](https://raw.githubusercontent.com/Unril/vscode-rider-light-minimal-theme/master/img/code_dark/ts.png)
- [JavaScript](https://raw.githubusercontent.com/Unril/vscode-rider-light-minimal-theme/master/img/code_dark/js.png)
- [Python](https://raw.githubusercontent.com/Unril/vscode-rider-light-minimal-theme/master/img/code_dark/py.png)
- [Markdown](https://raw.githubusercontent.com/Unril/vscode-rider-light-minimal-theme/master/img/code_dark/md.png)
- [YAML](https://raw.githubusercontent.com/Unril/vscode-rider-light-minimal-theme/master/img/code_dark/yaml.png)
- [JSON](https://raw.githubusercontent.com/Unril/vscode-rider-light-minimal-theme/master/img/code_dark/json.png)
- [HTML](https://raw.githubusercontent.com/Unril/vscode-rider-light-minimal-theme/master/img/code_dark/html.png)
- [CSS](https://raw.githubusercontent.com/Unril/vscode-rider-light-minimal-theme/master/img/code_dark/css.png)

## Installation

Install Rider Light Minimal from the [VS Code Marketplace][marketplace], or from [Open VSX][open-vsx] in editors that install extensions from there, such as VSCodium. From the command line:

```bash
code --install-extension NikolaiFedorov.vscode-rider-light-minimal-theme
```

Then pick `Rider Light Minimal` or `Rider Light Minimal Dark` with `Preferences: Color Theme` (`Ctrl+K Ctrl+T`, or `Cmd+K Cmd+T` on macOS).

## Settings

Disable the themed Markdown preview to fall back to the default VS Code style:

```json
{
  "rider-light-minimal.markdownPreview.enabled": false
}
```

If an open preview doesn't update immediately, run `Markdown: Refresh Preview` from the command palette.

See [CONTRIBUTING.md][contributing] for generator usage, local testing, and development setup.

## License

[MIT][license]

[ci]: https://github.com/Unril/vscode-rider-light-minimal-theme/actions/workflows/ci.yml
[contributing]: https://github.com/Unril/vscode-rider-light-minimal-theme/blob/master/CONTRIBUTING.md
[license]: https://github.com/Unril/vscode-rider-light-minimal-theme/blob/master/LICENSE.md
[marketplace]: https://marketplace.visualstudio.com/items?itemName=NikolaiFedorov.vscode-rider-light-minimal-theme
[open-vsx]: https://open-vsx.org/extension/NikolaiFedorov/vscode-rider-light-minimal-theme
[kotlin-lsp]: https://github.com/Kotlin/kotlin-lsp
[basedpyright]: https://github.com/detachhead/basedpyright
