"""Read the selectors and declarations exercised by preview contract tests."""

from collections.abc import Iterable, Iterator
from typing import NamedTuple

import tinycss2
from tinycss2.ast import AtRule, Declaration, LiteralToken, Node, ParseError, QualifiedRule


class CssRule(NamedTuple):
    context: tuple[str, ...]
    selector: str
    declarations: dict[str, str]


def css_rules(css: str) -> Iterator[CssRule]:
    return _rules(tinycss2.parse_stylesheet(css, skip_comments=True, skip_whitespace=True), ())


def _rules(nodes: Iterable[Node], context: tuple[str, ...]) -> Iterator[CssRule]:
    for node in nodes:
        assert not isinstance(node, ParseError), f"CSS line {node.source_line}: {node.message}"
        if isinstance(node, AtRule) and node.content is not None:
            condition = f"@{node.at_keyword} {tinycss2.serialize(node.prelude).strip()}"
            yield from _rules(tinycss2.parse_blocks_contents(node.content), (*context, condition))
        elif isinstance(node, QualifiedRule):
            declarations: dict[str, str] = {}
            for entry in tinycss2.parse_blocks_contents(node.content):
                assert not isinstance(entry, ParseError), f"CSS line {entry.source_line}: {entry.message}"
                if isinstance(entry, Declaration):
                    declarations[entry.name] = tinycss2.serialize(entry.value).strip()
            tokens: list[Node] = []
            for token in node.prelude:
                if isinstance(token, LiteralToken) and token.value == ",":
                    yield CssRule(context, tinycss2.serialize(tokens).strip(), declarations)
                    tokens.clear()
                else:
                    tokens.append(token)
            yield CssRule(context, tinycss2.serialize(tokens).strip(), declarations)
