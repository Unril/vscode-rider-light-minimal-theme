"""Language protocol, shared types, and BaseLanguage default implementation."""

from abc import ABC, abstractmethod
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Protocol, TypedDict

from theme_gen.core.font_style import FontStyle
from theme_gen.core.tcol import TCol
from theme_gen.palette.theme import Theme


@dataclass(frozen=True)
class TokenColorRule:
    """A single VS Code tokenColors entry.

    Scope accepts a string or a sequence of strings. Color and style are optional and omitted from output when absent.
    """

    name: str
    scope: str | Sequence[str]
    color: TCol | None = None
    style: FontStyle | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.scope, str):
            object.__setattr__(self, "scope", tuple(self.scope))

    def to_dict(self) -> dict[str, object]:
        """Serialize to VS Code tokenColors format."""
        settings: dict[str, str] = {}
        if self.color is not None:
            settings["foreground"] = self.color.hex
        if self.style is not None:
            settings["fontStyle"] = self.style.value
        scopes = [self.scope] if isinstance(self.scope, str) else list(self.scope)
        # VS Code checks for the literal string "token.info-token" before appending
        # its default Output colors. A one-element list misses that check.
        scope = scopes[0] if len(scopes) == 1 and scopes[0].startswith("token.") else scopes
        return {"name": self.name, "scope": scope, "settings": settings}


def tcr(
    name: str,
    scope: str | Sequence[str],
    color: TCol | None = None,
    style: FontStyle | None = None,
) -> TokenColorRule:
    return TokenColorRule(name=name, scope=scope, color=color, style=style)


class SemanticTokenSettings(TypedDict, total=False):
    foreground: str
    fontStyle: str
    strikethrough: bool


@dataclass(frozen=True)
class SemanticTokenStyle:
    """A semantic token value with at least one setting and one way to express font style."""

    foreground: TCol | None = None
    font_style: FontStyle | None = None
    strikethrough: bool | None = None

    def __post_init__(self) -> None:
        if self.foreground is None and self.font_style is None and self.strikethrough is None:
            raise ValueError("Semantic token style needs a foreground or font style")
        if self.foreground is not None and self.foreground.a != 1.0:
            raise ValueError("Semantic token foreground must be opaque")
        if self.font_style is not None and self.strikethrough is not None:
            raise ValueError("Semantic token fontStyle and strikethrough cannot be combined")

    def to_dict(self) -> SemanticTokenSettings:
        settings: SemanticTokenSettings = {}
        if self.foreground is not None:
            settings["foreground"] = self.foreground.hex
        if self.font_style is not None:
            settings["fontStyle"] = self.font_style.value
        if self.strikethrough is not None:
            settings["strikethrough"] = self.strikethrough
        return settings


type SemanticTokenValue = TCol | SemanticTokenStyle
type SemanticTokenColors = dict[str, str | SemanticTokenSettings]


class Language(Protocol):
    """Contract for language-specific token providers."""

    @property
    def id(self) -> str: ...

    def textmate_rules(self, theme: Theme) -> list[TokenColorRule]: ...

    def semantic_token_overrides(self, theme: Theme) -> dict[str, SemanticTokenValue]: ...


class BaseLanguage(ABC):
    """Default implementation -- empty semantic overrides.

    Per-language classes inherit this and implement id + textmate_rules(). Override semantic_token_overrides() only when the language has entries.
    """

    @property
    @abstractmethod
    def id(self) -> str: ...

    @abstractmethod
    def textmate_rules(self, theme: Theme) -> list[TokenColorRule]: ...

    def semantic_token_overrides(
        self,
        theme: Theme,  # noqa: ARG002  # pyright: ignore[reportUnusedParameter]
    ) -> dict[str, SemanticTokenValue]:
        return {}
