"""Render user-authored problem descriptions as safe Markdown HTML."""

from html.parser import HTMLParser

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


def render_markdown(source):
    rendered = markdown.markdown(
        source or "",
        extensions=["fenced_code", "tables", "sane_lists"],
    )
    safe_html = bleach.clean(
        rendered,
        tags=_ALLOWED_TAGS,
        attributes=_ALLOWED_ATTRIBUTES,
        protocols={"http", "https", "mailto"},
        strip=True,
    )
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
