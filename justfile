# Task runner for the theme generator (theme_gen/) and repo configs. `just` lists recipes.

[windows]
set shell := ['pwsh.exe', '-NoLogo', '-NoProfile', '-CommandWithArgs']

npm := if os_family() == 'windows' { 'npm.cmd' } else { 'npm' }
npm_bin_suffix := if os_family() == 'windows' { '.cmd' } else { '' }

[private]
_default:
    @just --list

# Regenerate themes/*.json and styles/markdown-variables.css from theme_gen/
[group('python')]
gen:
    uv run -m theme_gen

# PowerShell includes the recipe name in $args. POSIX shells put it in $0.
# Run the Python tests (extra args pass through, e.g. `just py-test -k "snapshot and not Dark"`)
[group('python')]
[positional-arguments]
py-test *args:
    uv run pytest {{ if os_family() == 'windows' { '@($args | Select-Object -Skip 1)' } else { '"$@"' } }}

# Lint without writing (ruff check + ruff format --check); the read-only half of py-fmt
[group('python')]
py-lint:
    uv run ruff check .
    uv run ruff format --check .

# Warnings fail too. The baseline is currently empty. If it contains entries later, basedpyright suppresses those
# diagnostics and removes resolved entries on its next run. Review any baseline diff before committing it.

# Type-check with basedpyright; only diagnostics not in the baseline fail
[group('python')]
py-typecheck:
    uv run basedpyright

# Reflow docstrings, then lint-fix and format (docformatter + ruff check --fix + ruff format)
[group('python')]
py-fmt: _format-docstrings
    uv run ruff check --fix .
    uv run ruff format .

# docformatter runs before Ruff and exits 3 when it reformats files.
[private]
[unix]
_format-docstrings:
    uv run docformatter --in-place theme_gen || [ $? -eq 3 ]

[private]
[windows]
_format-docstrings:
    $ErrorActionPreference = 'Stop'; uv run docformatter --in-place theme_gen; if ($LASTEXITCODE -eq 3) { exit 0 }; exit $LASTEXITCODE

# Lint, type-check, then test -- the gate after Python changes
[group('python')]
py-verify: py-lint py-typecheck py-test

# Upgrade the locked Python dependencies and sync; does NOT verify -- review the uv.lock diff, then run py-verify
[group('python')]
py-update:
    uv lock --upgrade
    uv sync --locked

# Install test/'s JS dev dependencies (markdown-it, prettier, vsce, ovsx) from its lockfile, without install scripts
[private]
_js-deps:
    {{ npm }} --prefix test ci --ignore-scripts --no-audit --no-fund

# Run the extension behavior tests (node:test)
[group('extension')]
js-test: _js-deps
    node --test test/extension.test.js test/markdown-preview.test.js

# Check the extension's JS formatting without writing; the read-only half of js-fmt
[group('extension')]
js-lint: _js-deps
    ./test/node_modules/.bin/prettier{{ npm_bin_suffix }} --check 'src/**/*.js' 'test/*.js'

# Format the extension's JS with prettier (.prettierrc.json; indent and width come from .editorconfig)
[group('extension')]
js-fmt: _js-deps
    ./test/node_modules/.bin/prettier{{ npm_bin_suffix }} --write 'src/**/*.js' 'test/*.js'

# Upgrade test/package-lock.json within the package.json ranges; does NOT verify -- review the diff, then run test
[group('extension')]
js-update:
    {{ npm }} --prefix test update --ignore-scripts --no-audit --no-fund

# Release build: run every test, regenerate themes/ and styles/, then package the .vsix
[group('extension')]
package: test gen
    ./test/node_modules/.bin/vsce{{ npm_bin_suffix }} package

# Build and install the current checkout in local VS Code
[group('extension')]
install: package
    code --install-extension "./{{ `node -p "const p = require('./package.json'); p.name + '-' + p.version"` }}.vsix" --force

# Remove the extension from local VS Code
[group('extension')]
remove:
    code --uninstall-extension "{{ `node -p "const p = require('./package.json'); p.publisher + '.' + p.name"` }}"

# Format TOML files (taplo; scope in .taplo.toml)
[group('config')]
config-fmt:
    uv run taplo fmt

# Format everything: TOML, then Python, then JS
fmt: config-fmt py-fmt js-fmt

# Run every check: the Python gate (lint, type-check, tests), the JS format check, then the extension behavior tests
test: py-verify js-lint js-test

# Upgrade every locked dependency, Python then JS; does NOT verify -- review the lockfile diffs, then run test
update: py-update js-update
