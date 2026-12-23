"""Render user-authored problem descriptions as safe Markdown HTML."""

from html.parser import HTMLParser
from html import escape, unescape
import re

import bleach
import markdown
from markupsafe import Markup


_ALLOWED_TAGS = set(bleach.sanitizer.ALLOWED_TAGS) | {
    "p", "br", "hr", "h1", "h2", "h3", "h4", "h5", "h6",
    "pre", "code", "blockquote", "ul", "ol", "li", "table",
    "thead", "tbody", "tr", "th", "td", "del", "sup", "sub",
}
_ALLOWED_ATTRIBUTES = {
    "a": ["href", "title"],
    "code": ["class"],
    "pre": ["class"],
    "th": ["align"],
    "td": ["align"],
}

_MATH_OR_CODE = re.compile(
    r"```[^\n]*\n[\s\S]*?```|~~~[^\n]*\n[\s\S]*?~~~|`+[^`\n]*`+|"
    r"\\\([\s\S]*?\\\)|\\\[[\s\S]*?\\\]|\$\$[\s\S]*?\$\$|(?<!\\)\$(?!\$)[^$\n]+?\$"
)


def render_markdown(source):
    math = []

    def protect(match):
        value = match.group(0)
        if value.startswith(("`", "~~~")):
            return value
        marker = f"ARPAMATHPLACEHOLDER{len(math)}END"
        math.append(value)
        return marker

    source = _MATH_OR_CODE.sub(protect, source or "")
    rendered = markdown.markdown(
        source,
        extensions=["fenced_code", "tables", "sane_lists"],
    )
    safe_html = bleach.clean(
        rendered,
        tags=_ALLOWED_TAGS,
        attributes=_ALLOWED_ATTRIBUTES,
        protocols={"http", "https", "mailto"},
        strip=True,
    )
    for index, expression in enumerate(math):
        safe_html = safe_html.replace(f"ARPAMATHPLACEHOLDER{index}END", escape(expression))
    return Markup(safe_html)


class _TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []

    def handle_data(self, data):
        self.parts.append(data)


def markdown_preview_text(source):
    parser = _TextExtractor()
    parser.feed(str(render_markdown(source)))
    return " ".join(" ".join(parser.parts).split())
