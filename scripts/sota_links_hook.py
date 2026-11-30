"""MkDocs hook: link each identifier cited on the state of the art page to its row (decision SOA-IDX).

On docs/01-state-of-the-art/index.md (and its French and Spanish versions, if they exist), each mention
of an identifier (R12, C03, OM1, SB015, WEB04, T1, M1, ...) becomes a link to its row on the page
docs/01-state-of-the-art/identifiers.md, with the short title on hover. Headings, code, existing links, URLs and HTML
tags are left unchanged. The page source is not modified.

Declared in mkdocs.yml under hooks:.
"""

from __future__ import annotations

import functools
import importlib.util
import pathlib
import re

PAGES = {
    "01-state-of-the-art/index.md",
    "01-state-of-the-art/index.fr.md",
    "01-state-of-the-art/index.es.md",
}
TARGET = "identifiers.md"
FENCE = re.compile(r"^\s*(```|~~~)")
HEADING = re.compile(r"^\s{0,3}#{1,6}\s")
# Spans never rewritten: inline code, links and images, HTML tags and autolinks, bare URLs.
PROTECTED = re.compile(r"`[^`]*`|!?\[[^\]]*\]\([^)]*\)|<[^>]+>|https?://[^\s)|]+")


@functools.lru_cache(maxsize=1)
def _index():
    path = pathlib.Path(__file__).with_name("sota_index.py")
    spec = importlib.util.spec_from_file_location("sota_index", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def titles() -> dict[str, str]:
    """Short title of every known identifier, made safe for a link title in a table."""
    index = _index()
    return {
        key: index.short_title(row["title"]).replace('"', "'").replace("|", "/")
        for key, row in index.index_rows().items()
    }


def _link_text(text: str, known: dict[str, str], pattern: re.Pattern[str]) -> str:
    def replace(match: re.Match[str]) -> str:
        key = match.group(0)
        if key not in known:
            return key
        return f'[{key}]({TARGET}#id-{key.lower()} "{known[key]}")'

    return pattern.sub(replace, text)


def _link_line(line: str, known: dict[str, str], pattern: re.Pattern[str]) -> str:
    parts = []
    position = 0
    for match in PROTECTED.finditer(line):
        parts.append(_link_text(line[position : match.start()], known, pattern))
        parts.append(match.group(0))
        position = match.end()
    parts.append(_link_text(line[position:], known, pattern))
    return "".join(parts)


def link_identifiers(markdown: str, known: dict[str, str]) -> str:
    """Rewrite the mentions of the known identifiers as links, outside the protected parts."""
    pattern = _index().ID_PATTERN
    lines = []
    in_fence = False
    for line in markdown.split("\n"):
        if FENCE.match(line):
            in_fence = not in_fence
            lines.append(line)
        elif in_fence or HEADING.match(line):
            lines.append(line)
        else:
            lines.append(_link_line(line, known, pattern))
    return "\n".join(lines)


def on_page_markdown(markdown, page, **kwargs):
    if page.file.src_uri not in PAGES:
        return markdown
    return link_identifiers(markdown, titles())
