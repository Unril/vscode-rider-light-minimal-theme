"""Query token segments from exported .tokens.yaml files.

Requires ruamel.yaml (YAML 1.2 parser, in the `dev` dependency group). PyYAML cannot parse these files because the extension emits unquoted `=` which PyYAML interprets as the YAML 1.1 !!value tag.

Usage:
    uv run -m theme_gen.token_query FILE SNIPPET
    uv run -m theme_gen.token_query FILE --scope PATTERN
"""

import argparse
import sys
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import NotRequired, TypedDict, cast

from ruamel.yaml import YAML
from ruamel.yaml.error import YAMLError


class _TextMate(TypedDict, total=False):
    scope: object
    rest: list[object] | None


class _Semantic(TypedDict, total=False):
    type: object
    modifiers: list[object] | None


class _ExportSegment(TypedDict):
    text: object
    span: NotRequired[object]
    textmate: NotRequired[_TextMate | None]
    semantic: NotRequired[_Semantic | None]


class _ExportLine(TypedDict):
    lineNumber: int | str
    sourceText: object
    segments: NotRequired[list[_ExportSegment] | None]


class _ExportStats(TypedDict):
    lineCount: int


class TokenExport(TypedDict, total=False):
    stats: _ExportStats
    lines: list[_ExportLine] | None


class _QueryArgs(argparse.Namespace):
    file: Path | None = None
    snippet: str | None = None
    scope: str | None = None


@dataclass(frozen=True)
class TokenSegment:
    """Single token segment from the export."""

    text: str
    line_number: int
    source_text: str
    span: tuple[int, int] | None  # absent from exports whose writer omits per-segment columns
    semantic_type: str | None
    semantic_modifiers: tuple[str, ...]
    textmate_most_specific: str | None
    textmate_scopes: tuple[str, ...]


def load_export(path: Path) -> TokenExport:
    """Load a .tokens.yaml file using ruamel.yaml (YAML 1.2)."""
    # The round-trip loader accepts the unquoted "=" tokens produced by the exporter.
    ry = YAML()
    with path.open(encoding="utf-8") as f:
        data = cast("object", ry.load(f))  # pyright: ignore[reportUnknownMemberType]
    if data is None:
        return {}
    if not isinstance(data, Mapping):
        raise TypeError("the token export must be a YAML mapping")
    return cast("TokenExport", data)


def _scope_list(value: object, field: str) -> tuple[str, ...]:
    if value is None:
        return ()
    if not isinstance(value, list):
        raise TypeError(f"{field} must be a YAML sequence")
    return tuple(str(item) for item in cast("list[object]", value) if item is not None)


def _parse_span(value: object, line_number: int) -> tuple[int, int] | None:
    if value is None:
        return None
    if isinstance(value, list):
        columns = [int(col) if isinstance(col, str) and col.isdecimal() else col for col in cast("list[object]", value)]
        match columns:
            case [int(start), int(end)] if (
                not isinstance(start, bool) and not isinstance(end, bool) and 0 <= start <= end
            ):
                return start, end
            case _:
                pass
    raise ValueError(f"line {line_number}: span must contain two nonnegative integer columns in ascending order")


def _parse_segment(seg: _ExportSegment, line_number: int, source_text: str) -> TokenSegment:
    tm: _TextMate = seg.get("textmate") or {}
    sem: _Semantic = seg.get("semantic") or {}
    semantic_type = sem.get("type")
    scope = tm.get("scope")
    return TokenSegment(
        text=str(seg["text"]),
        line_number=line_number,
        source_text=source_text,
        span=_parse_span(seg.get("span"), line_number),
        semantic_type=str(semantic_type) if semantic_type else None,
        semantic_modifiers=_scope_list(sem.get("modifiers"), "semantic.modifiers"),
        textmate_most_specific=str(scope) if scope is not None else None,
        textmate_scopes=_scope_list(tm.get("rest"), "textmate.rest"),
    )


def all_segments(data: TokenExport) -> list[TokenSegment]:
    """Flatten all lines into a list of TokenSegment."""
    return [
        _parse_segment(seg, int(line["lineNumber"]), str(line["sourceText"]))
        for line in data.get("lines") or ()
        for seg in line.get("segments") or ()
    ]


def query_snippet(data: TokenExport, snippet: str) -> list[TokenSegment]:
    """Find token segments whose source lines contain the snippet.

    Matches lines where `snippet` appears as a substring of sourceText, then returns all segments from those lines.
    """
    return [
        _parse_segment(seg, int(line["lineNumber"]), str(line["sourceText"]))
        for line in data.get("lines") or ()
        if snippet in str(line["sourceText"])
        for seg in line.get("segments") or ()
    ]


def query_scope(data: TokenExport, scope_pattern: str) -> list[TokenSegment]:
    """Find segments whose textmate mostSpecific scope contains the pattern."""
    return [
        seg for seg in all_segments(data) if seg.textmate_most_specific and scope_pattern in seg.textmate_most_specific
    ]


def _print_segments(segments: list[TokenSegment]) -> None:
    current_line = -1
    for seg in segments:
        if seg.line_number != current_line:
            if current_line != -1:
                print()
            print(f"L{seg.line_number}: {seg.source_text}")
            current_line = seg.line_number
        scope = seg.textmate_most_specific or "(none)"
        parts = [f"{seg.span[0]}-{seg.span[1]}"] if seg.span is not None else []
        parts += [repr(seg.text), f"tm={scope}"]
        if seg.semantic_type:
            parts.append(f"sem={'.'.join((seg.semantic_type, *seg.semantic_modifiers))}")
        print(f"  {' '.join(parts)}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Query token segments from exported .tokens.yaml files.",
    )
    _ = parser.add_argument("file", type=Path, help=".tokens.yaml file to query")
    group = parser.add_mutually_exclusive_group(required=True)
    _ = group.add_argument("snippet", nargs="?", help="substring to match in source lines")
    _ = group.add_argument("--scope", help="substring to match in textmate mostSpecific scope")
    args = _QueryArgs()
    _ = parser.parse_args(namespace=args)

    pattern = args.scope if args.scope is not None else args.snippet
    path = args.file
    # argparse requires the path and one of the two query arguments.
    assert path is not None
    assert pattern is not None
    try:
        data = load_export(path)
        segments = query_scope(data, pattern) if args.scope is not None else query_snippet(data, pattern)
    except (OSError, YAMLError, ValueError, TypeError, LookupError, AttributeError) as error:
        parser.error(f"{path}: {error}")

    if not segments:
        print(f"No matches for {pattern!r}")
        sys.exit(0)

    _print_segments(segments)


if __name__ == "__main__":
    main()
