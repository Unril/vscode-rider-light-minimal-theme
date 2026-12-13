"""Read the selectors and declarations exercised by preview contract tests."""

from collections.abc import Iterable, Iterator
from itertools import pairwise
from typing import NamedTuple

import tinycss2
from tinycss2.ast import (
    AtRule,
    Comment,
    Declaration,
    IdentToken,
    LiteralToken,
    Node,
    ParseError,
    QualifiedRule,
    WhitespaceToken,
)


class CssRule(NamedTuple):
    context: tuple[str, ...]
    selector_tokens: tuple[Node, ...]
    declarations: dict[str, str]

    @property
    def selector(self) -> str:
        return tinycss2.serialize(self.selector_tokens).strip()

    def requires_wrapper(self, wrapper: str) -> bool:
        """Check for a positive wrapper class followed by a descendant or child path, or the wrapper itself."""
        selector = [token for token in self.selector_tokens if not isinstance(token, Comment)]
        for index, (dot, name) in enumerate(pairwise(selector)):
            if not (
                isinstance(dot, LiteralToken)
                and dot.value == "."
                and isinstance(name, IdentToken)
                and name.value == wrapper
            ):
                continue
            tail = selector[index + 2 :]
            for offset, token in enumerate(tail):
                if isinstance(token, WhitespaceToken):
                    next_token = next(
                        (part for part in tail[offset + 1 :] if not isinstance(part, WhitespaceToken)), None
                    )
                    return not _crosses_wrapper_boundary(next_token)
                if isinstance(token, LiteralToken) and token.value == ">":
                    return True
                if _crosses_wrapper_boundary(token):
                    return False
            return True
        return False


def _crosses_wrapper_boundary(token: Node | None) -> bool:
    return isinstance(token, LiteralToken) and token.value in {"+", "~", "||"}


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
                assert not isinstance(entry, (QualifiedRule, AtRule)), f"Nested CSS rule on line {entry.source_line}"
                if isinstance(entry, Declaration):
                    declarations[entry.name] = tinycss2.serialize(entry.value).strip()
            tokens: list[Node] = []
            for token in node.prelude:
                if isinstance(token, LiteralToken) and token.value == ",":
                    yield CssRule(context, tuple(tokens), declarations)
                    tokens.clear()
                else:
                    tokens.append(token)
            yield CssRule(context, tuple(tokens), declarations)
