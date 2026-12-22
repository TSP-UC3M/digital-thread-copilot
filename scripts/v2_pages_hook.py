"""MkDocs hook: show the pages added for version 2 in teal (decision V2-TEAL, 2026-12-16) and those added
for version 3 in bordeaux (decision V3-BORDEAUX, 2026-12-22).

A page whose front matter has `status: v2` or `status: v3` gets the mark of its version in the menu (status
of the theme, label in mkdocs.yml under extra.status) and its content inside `<div class="v2">` or
`<div class="v3">`, styled in docs/stylesheets/extra.css. Text added on an older page is marked in the page:
`{ .v2 }` or `{ .v3 }` after a paragraph, a heading or a list item (attr_list), `<span class="v2">...</span>`
or `<span class="v3">...</span>` inside a table cell. The page source is not modified.

Declared in mkdocs.yml under hooks:.
"""

from __future__ import annotations

VERSIONS = ("v2", "v3")


def wrap(html: str, version: str) -> str:
    return f'<div class="{version}">\n{html}\n</div>'


def on_page_content(html, page, **kwargs):
    status = page.meta.get("status")
    return wrap(html, status) if status in VERSIONS else html
