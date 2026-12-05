"""HTML-safe strings, implemented on the standard library alone.

This is pboot's in-house replacement for ``markupsafe``: :class:`Markup`,
:func:`escape`, :func:`escape_silent`, :func:`soft_str` and
:class:`EscapeFormatter`. The template engine uses it to decide whether a value
may be written into HTML verbatim; the behaviour matches markupsafe's, including
the entity spellings it produces.
"""

from __future__ import annotations

import re
from collections.abc import Iterable, Mapping
from html import unescape as _html_unescape
from string import Formatter
from typing import Any

__all__ = ["EscapeFormatter", "Markup", "escape", "escape_silent", "soft_str"]

_striptags_re = re.compile(r"(<!--.*?-->|<[^>]*>)")

#: The five characters HTML cares about, in the order markupsafe replaces them.
_escape_map = {
    ord("&"): "&amp;",
    ord("<"): "&lt;",
    ord(">"): "&gt;",
    ord("'"): "&#39;",
    ord('"'): "&#34;",
}


def _escape_inner(s: str) -> str:
    return s.translate(_escape_map)


def escape(s: Any) -> Markup:
    """Convert a value to a :class:`Markup` string, escaping as needed.

    Objects that implement ``__html__`` are treated as already safe.
    """
    if hasattr(s, "__html__"):
        return Markup(s.__html__())
    return Markup(_escape_inner(str(s)))


_escape = escape


class Markup(str):
    """A string that is safe to use in HTML and XML.

    Values of this type are not escaped when interpolated into a template. Every
    operation that returns a string returns a :class:`Markup` again, and every
    operation that combines this value with a plain string escapes that string
    first.
    """

    __slots__ = ()

    def __new__(  # noqa: PYI034 - returns an instance, but typed for subclass clarity
        cls, object: Any = "", encoding: str | None = None, errors: str = "strict"
    ) -> Markup:
        if hasattr(object, "__html__"):
            object = object.__html__()

        if encoding is None:
            return super().__new__(cls, object)
        return super().__new__(cls, object, encoding, errors)

    def __html__(self) -> Markup:
        return self

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}({super().__repr__()})"

    def __html_format__(self, format_spec: str) -> Markup:
        if format_spec:
            raise ValueError("Unsupported format specification for Markup.")
        return self

    def __getitem__(self, key: Any) -> Markup:
        return self.__class__(super().__getitem__(key))

    def __add__(self, value: Any) -> Markup:
        if isinstance(value, str) or hasattr(value, "__html__"):
            return self.__class__(super().__add__(self.escape(value)))
        return NotImplemented

    def __mul__(self, num: int) -> Markup:
        return self.__class__(super().__mul__(num))

    def __radd__(self, value: Any) -> Markup:
        return self.__class__(super().__add__(self.escape(value)))

    def __rmul__(self, num: int) -> Markup:
        return self.__class__(super().__mul__(num))

    def __mod__(self, value: Any) -> Markup:
        if isinstance(value, tuple):
            value = tuple(_MarkupEscapeHelper(x, self.escape) for x in value)
        elif hasattr(type(value), "__getitem__") and not isinstance(value, str):
            value = _MarkupEscapeHelper(value, self.escape)
        else:
            value = (_MarkupEscapeHelper(value, self.escape),)
        return self.__class__(super().__mod__(value))

    def join(self, seq: Iterable[Any]) -> Markup:
        return self.__class__(super().join(map(self.escape, seq)))

    def split(self, sep: str | None = None, maxsplit: int = -1) -> list[Markup]:
        return [self.__class__(v) for v in super().split(sep, maxsplit)]

    def rsplit(self, sep: str | None = None, maxsplit: int = -1) -> list[Markup]:
        return [self.__class__(v) for v in super().rsplit(sep, maxsplit)]

    def splitlines(self, keepends: bool = False) -> list[Markup]:
        return [self.__class__(v) for v in super().splitlines(keepends)]

    def partition(self, sep: str) -> tuple[Markup, Markup, Markup]:
        a, b, c = super().partition(sep)
        return self.__class__(a), self.__class__(b), self.__class__(c)

    def rpartition(self, sep: str) -> tuple[Markup, Markup, Markup]:
        a, b, c = super().rpartition(sep)
        return self.__class__(a), self.__class__(b), self.__class__(c)

    def unescape(self) -> str:
        """Convert escaped markup back into a text string, entity by entity."""
        if "&" not in self:
            return str(self)
        return _html_unescape(str(self))

    def striptags(self) -> str:
        """Remove tags, then unescape and collapse whitespace.

        Unclosed tags are dropped together with everything after them, which is
        what markupsafe does.
        """
        value = str(self)
        parts: list[str] = []
        pos = 0

        while (start := value.find("<", pos)) != -1:
            if value.startswith("<!--", start):
                end = value.find("-->", start + 4)
                if end == -1:
                    break
                end += 3
            else:
                end = value.find(">", start)
                if end == -1:
                    break
                end += 1

            parts.append(value[pos:start])
            pos = end

        if pos > 0:
            parts.append(value[pos:])
            value = "".join(parts)

        return self.__class__(" ".join(value.split())).unescape()

    def format(self, *args: Any, **kwargs: Any) -> Markup:
        formatter = EscapeFormatter(self.escape)
        return self.__class__(formatter.vformat(self, args, kwargs))

    def format_map(self, mapping: Mapping[str, Any]) -> Markup:
        formatter = EscapeFormatter(self.escape)
        return self.__class__(formatter.vformat(self, (), mapping))

    @classmethod
    def escape(cls, s: Any) -> Markup:
        """Escape a value, returning an instance of ``cls``."""
        rv = _escape(s)
        if rv.__class__ is not cls:
            return cls(rv)
        return rv

    def replace(self, old: str, new: Any, count: int = -1) -> Markup:
        """Replace ``old`` with an escaped ``new``."""
        return self.__class__(super().replace(old, self.escape(new), count))

    def ljust(self, width: int, fillchar: Any = " ") -> Markup:
        return self.__class__(super().ljust(width, self.escape(fillchar)))

    def rjust(self, width: int, fillchar: Any = " ") -> Markup:
        return self.__class__(super().rjust(width, self.escape(fillchar)))

    def center(self, width: int, fillchar: Any = " ") -> Markup:
        return self.__class__(super().center(width, self.escape(fillchar)))

    def translate(self, table: Any) -> Markup:
        return self.__class__(
            super().translate({k: self.escape(v) for k, v in table.items()})
        )


class _MarkupEscapeHelper:
    """Wraps an object so that ``%``-formatting escapes it before printing."""

    def __init__(self, obj: Any, escape: Any) -> None:
        self.obj = obj
        self.escape = escape

    def __getitem__(self, key: Any) -> _MarkupEscapeHelper:
        return self.__class__(self.obj[key], self.escape)

    def __repr__(self) -> str:
        return str(self.escape(repr(self.obj)))

    def __str__(self) -> str:
        return str(self.escape(self.obj))

    def __int__(self) -> int:
        return int(self.obj)

    def __float__(self) -> float:
        return float(self.obj)


def escape_silent(s: Any) -> Markup:
    """Like :func:`escape`, but turns ``None`` into an empty string."""
    if s is None:
        return Markup()
    return escape(s)


def soft_str(s: Any) -> str:
    """Convert a value to a string only if it is not one already."""
    if not isinstance(s, str):
        s = str(s)
    return s


class EscapeFormatter(Formatter):
    """A :class:`string.Formatter` that escapes every interpolated value."""

    def __init__(self, escape: Any) -> None:
        self.escape = escape

    def format_field(self, value: Any, format_spec: str) -> str:
        if hasattr(value, "__html_format__"):
            rv = value.__html_format__(format_spec)
        elif hasattr(value, "__html__"):
            if format_spec:
                raise ValueError(
                    f"Format specifier {format_spec!r} given on object with __html__,"
                    " it is not allowed."
                )
            rv = self.escape(value)
        else:
            rv = self.escape(format(value, format_spec))
        return str(rv)


# Wrap the plain ``str`` methods that return a string, so they keep returning
# ``Markup``. Derived from markupsafe's list; anything missing here still works,
# it just hands back a plain ``str``.
for _name in (
    "capitalize",
    "casefold",
    "expandtabs",
    "lower",
    "lstrip",
    "removeprefix",
    "removesuffix",
    "rstrip",
    "strip",
    "swapcase",
    "title",
    "upper",
    "zfill",
):
    def _wrapper(self: Markup, *args: Any, __name: str = _name, **kwargs: Any) -> Markup:
        return Markup(getattr(str, __name)(self, *args, **kwargs))

    _wrapper.__name__ = _name
    _wrapper.__qualname__ = f"Markup.{_name}"
    _wrapper.__doc__ = getattr(str, _name).__doc__
    setattr(Markup, _name, _wrapper)

del _name, _wrapper