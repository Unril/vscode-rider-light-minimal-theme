"""token_query CLI over exported .tokens.yaml files, with and without per-segment spans."""

import sys
from pathlib import Path

import pytest

from theme_gen.token_query import all_segments, load_export, main

# Only some exporters write `span`; the Python/TS/... exports in examples/ omit it, the C# one has it.
_SEGMENT = "      - text: import\n        textmate: { scope: keyword.control.import.python, rest: [ source.python ] }\n"
_EXPORT_HEADER = "lines:\n  - lineNumber: 3\n    sourceText: import math\n    segments:\n"


def _run_cli(
    export_text: str,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    *args: str,
) -> str:
    export = tmp_path / "sample.py.tokens.yaml"
    _ = export.write_text(export_text, encoding="utf-8")
    monkeypatch.setattr(sys, "argv", ["token_query", str(export), *(args or ("import",))])
    main()
    return capsys.readouterr().out


def test_prints_segments_of_export_without_spans(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    out = _run_cli(_EXPORT_HEADER + _SEGMENT, tmp_path, monkeypatch, capsys)

    assert out == "L3: import math\n  'import' tm=keyword.control.import.python\n"


def test_prints_span_when_export_has_one(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    out = _run_cli(_EXPORT_HEADER + _SEGMENT + "        span: [ 0, 6 ]\n", tmp_path, monkeypatch, capsys)

    assert out == "L3: import math\n  0-6 'import' tm=keyword.control.import.python\n"


def test_empty_scope_matches_scoped_tokens_and_prints_modifiers(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    header = _EXPORT_HEADER.replace("import math", "import café")
    segment = _SEGMENT.replace("rest: [ source.python ]", "rest: null")
    segment += "        semantic: { type: keyword, modifiers: [declaration] }\n"
    out = _run_cli(header + segment, tmp_path, monkeypatch, capsys, "--scope", "")
    assert out == "L3: import café\n  'import' tm=keyword.control.import.python sem=keyword.declaration\n"


def test_normalizes_non_string_semantic_modifiers(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    segment = _SEGMENT + "        semantic: { type: keyword, modifiers: [declaration, 123, null] }\n"
    out = _run_cli(_EXPORT_HEADER + segment, tmp_path, monkeypatch, capsys)
    assert out == "L3: import math\n  'import' tm=keyword.control.import.python sem=keyword.declaration.123\n"


def test_empty_semantic_type_is_absent() -> None:
    segments = all_segments(
        {"lines": [{"lineNumber": 1, "sourceText": "x", "segments": [{"text": "x", "semantic": {"type": ""}}]}]}
    )
    assert segments[0].semantic_type is None


def test_scope_query_searches_numeric_yaml_scope_as_text(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    segment = _SEGMENT.replace("keyword.control.import.python", "123")
    out = _run_cli(_EXPORT_HEADER + segment, tmp_path, monkeypatch, capsys, "--scope", "23")
    assert out == "L3: import math\n  'import' tm=123\n"


@pytest.mark.parametrize(
    ("segment", "field"),
    [
        (_SEGMENT.replace("[ source.python ]", "source.python"), "textmate.rest"),
        (_SEGMENT + "        semantic: { type: keyword, modifiers: readonly }\n", "semantic.modifiers"),
    ],
)
def test_scalar_scope_collections_report_an_input_error(
    segment: str, field: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    with pytest.raises(SystemExit) as exc_info:
        _ = _run_cli(_EXPORT_HEADER + segment, tmp_path, monkeypatch, capsys)
    assert exc_info.value.code == 2  # noqa: PLR2004
    assert f"{field} must be a YAML sequence" in capsys.readouterr().err


def test_accepts_unquoted_equals_tokens(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    segment = _SEGMENT.replace("- text: import", "- text: =")
    out = _run_cli(_EXPORT_HEADER + segment, tmp_path, monkeypatch, capsys)
    assert out == "L3: import math\n  '=' tm=keyword.control.import.python\n"


@pytest.mark.parametrize("contents", ["", "lines: null\n", _EXPORT_HEADER + "      null\n"])
def test_null_collections_report_no_matches(
    contents: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    with pytest.raises(SystemExit) as exc_info:
        _ = _run_cli(contents, tmp_path, monkeypatch, capsys, "--scope", "python")
    assert exc_info.value.code == 0
    assert capsys.readouterr().out == "No matches for 'python'\n"


@pytest.mark.parametrize("span", ['"12"', "[2,1]", "[false,true]", "[1.2,2]", "[1,2,3]", "[-1,0]"])
def test_invalid_spans_report_line(
    span: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    with pytest.raises(SystemExit) as exc_info:
        _ = _run_cli(_EXPORT_HEADER + _SEGMENT + f"        span: {span}\n", tmp_path, monkeypatch, capsys)
    assert exc_info.value.code == 2  # noqa: PLR2004
    assert "line 3: span" in capsys.readouterr().err


def test_accepts_numeric_string_columns() -> None:
    segments = all_segments(
        {"lines": [{"lineNumber": 1, "sourceText": "x", "segments": [{"text": "x", "span": ["0", "1"]}]}]}
    )
    assert segments[0].span == (0, 1)


_EXAMPLES = Path(__file__).resolve().parents[2] / "examples"


_EXPORTS = sorted(_EXAMPLES.rglob("*.tokens.yaml"))


@pytest.mark.parametrize("export", _EXPORTS, ids=[path.name for path in _EXPORTS])
def test_export_tracks_source_text_and_utf16_spans(export: Path) -> None:
    source = export.with_name(export.name.removesuffix(".tokens.yaml"))
    lines = source.read_text(encoding="utf-8-sig").split("\n")
    data = load_export(export)
    assert "stats" in data
    assert data["stats"]["lineCount"] == len(lines), source
    for line in data.get("lines") or ():
        number = int(line["lineNumber"])
        assert 1 <= number <= len(lines)
        assert line["sourceText"] == lines[number - 1], (source, number)
    for segment in all_segments(data):
        if segment.span is not None:
            start, end = segment.span
            encoded = segment.source_text.encode("utf-16-le")
            assert 0 <= start <= end <= len(encoded) // 2, (source, segment)
            assert encoded[start * 2 : end * 2].decode("utf-16-le") == segment.text, (source, segment)
