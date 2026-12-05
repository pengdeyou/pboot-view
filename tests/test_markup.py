"""Byte-for-byte comparison against the real markupsafe.

``markupsafe`` is a test-only reference here: every assertion shapes the same
call on both implementations and compares the result, so the in-house version
cannot drift silently. The module is skipped when markupsafe is not installed.
"""

from __future__ import annotations

import pytest

markupsafe = pytest.importorskip("markupsafe")

from pboot_web.view.markup import (  # noqa: E402
    EscapeFormatter,
    Markup,
    escape,
    escape_silent,
    soft_str,
)

VALUES = [
    "",
    "plain",
    "<b>x</b>",
    "<script>alert('x')</script>",
    'quote " and apostrophe \'',
    "amp & amp",
    "unicode 中文 🦆",
    "newline\nand\ttab",
    "already &amp; escaped",
    "<a href='/x?a=1&b=2'>link</a>",
    "0",
    0,
    3.5,
    None,
    ["<i>"],
    {"k": "<v>"},
]


class HtmlThing:
    def __html__(self) -> str:
        return "<em>safe</em>"


@pytest.mark.parametrize("value", VALUES)
def test_escape_matches(value):
    expected = markupsafe.escape(value) if value is not None else markupsafe.Markup("")
    if value is None:
        assert escape_silent(value) == expected
        return
    assert escape(value) == markupsafe.escape(value)
    assert type(escape(value)) is Markup


@pytest.mark.parametrize("value", VALUES)
def test_escape_silent_matches(value):
    assert escape_silent(value) == markupsafe.escape_silent(value)


def test_escape_respects_html_protocol():
    assert escape(HtmlThing()) == markupsafe.escape(HtmlThing()) == "<em>safe</em>"
    assert type(escape(HtmlThing())) is Markup


@pytest.mark.parametrize("value", ["plain", 3, 4.25, None, ["a"]])
def test_soft_str_matches(value):
    assert soft_str(value) == markupsafe.soft_str(value)


@pytest.mark.parametrize(
    "left,right",
    [
        ("<i>a</i>", "<b>"),
        ("", "x"),
        ("&amp;", "&"),
        ("a", HtmlThing()),
    ],
)
def test_add_matches(left, right):
    assert Markup(left) + right == markupsafe.Markup(left) + right
    assert type(Markup(left) + right) is Markup


@pytest.mark.parametrize("spec,args", [("{}", ("<x>",)), ("{} {}", ("<x>", 3)), ("{0!r}", (HtmlThing(),))])
def test_format_matches(spec, args):
    assert Markup(spec).format(*args) == markupsafe.Markup(spec).format(*args)


@pytest.mark.parametrize("template,value", [("%s", "<x>"), ("%d", 7), ("%s-%s", ("<a>", "<b>"))])
def test_mod_matches(template, value):
    assert Markup(template) % value == markupsafe.Markup(template) % value


@pytest.mark.parametrize("sep,items", [(",", ["<a>", "b"]), ("", ["<a>", "b"]), ("-", [])])
def test_join_matches(sep, items):
    assert Markup(sep).join(items) == markupsafe.Markup(sep).join(items)
    assert type(Markup(sep).join(items)) is Markup


@pytest.mark.parametrize(
    "text",
    [
        "<b>a</b> c",
        "<!-- comment -->x",
        "<p>one</p>\n<p>two</p>",
        "no tags at all",
    ],
)
def test_striptags_matches(text):
    assert Markup(text).striptags() == markupsafe.Markup(text).striptags()


@pytest.mark.parametrize("text", ["&lt;a&gt;", "&amp;amp;", "&#39;x&#34;", "plain"])
def test_unescape_matches(text):
    assert Markup(text).unescape() == markupsafe.Markup(text).unescape()


@pytest.mark.parametrize("text", ["<b>a</b>", "ab"])
def test_slicing_and_str_methods_match(text):
    for name in ("upper", "lower", "title", "capitalize", "strip", "replace"):
        args = ("a", "b") if name == "replace" else ()
        ours = getattr(Markup(text), name)(*args)
        theirs = getattr(markupsafe.Markup(text), name)(*args)
        assert ours == theirs
        assert type(ours) is Markup
    assert Markup(text)[1:] == markupsafe.Markup(text)[1:]
    assert type(Markup(text)[1:]) is Markup


def test_split_and_partition_match():
    for sep in (",", "-"):
        assert Markup(f"a{sep}b").split(sep) == markupsafe.Markup(f"a{sep}b").split(sep)
        assert Markup(f"a{sep}b").partition(sep) == markupsafe.Markup(f"a{sep}b").partition(sep)


def test_escape_formatter_matches():
    ours = EscapeFormatter(escape)
    theirs = markupsafe.EscapeFormatter(markupsafe.escape)
    template = "<b>{}</b> {!r}"
    args = ("<x>", "y")
    assert ours.vformat(template, args, {}) == theirs.vformat(template, args, {})


def test_markup_is_a_str_subclass():
    value = Markup("<b>x</b>")
    assert isinstance(value, str)
    assert value.__html__() is value
    assert Markup(value) == value