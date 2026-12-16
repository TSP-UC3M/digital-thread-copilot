"""MkDocs hook: show the pages added for version 2 in teal (decision V2-TEAL, 2026-12-16).

A page whose front matter has `status: v2` gets the version 2 mark in the menu (status of the
theme, label in mkdocs.yml under extra.status) and its content inside `<div class="v2">`, styled
in docs/stylesheets/extra.css. Text added for version 2 on an older page is marked in the page:
`{ .v2 }` after a paragraph, a heading or a list item (attr_list), `<span class="v2">...</span>`
inside a table cell. The page source is not modified.

Declared in mkdocs.yml under hooks:.
"""

from __future__ import annotations

STATUS = "v2"


def is_v2(meta: dict) -> bool:
    return meta.get("status") == STATUS


def wrap(html: str) -> str:
    return f'<div class="v2">\n{html}\n</div>'


def on_page_content(html, page, **kwargs):
    return wrap(html) if is_v2(page.meta) else html
