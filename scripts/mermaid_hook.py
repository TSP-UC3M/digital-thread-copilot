"""MkDocs hook: load the diagram library from the site itself, on the pages that hold a diagram.

The theme loads Mermaid from unpkg.com when a page has a diagram, in the latest version of the day. When the
library is already on the page, the theme uses it: the hook adds the copy kept in docs/javascripts/vendor/
(npm package mermaid, version in the file name), and only where it is needed, since it is about 1 MB compressed.

To update: replace the file by dist/mermaid.min.js of the new version, checked against the integrity value of the
npm registry, and change LIBRARY.

Declared in mkdocs.yml under hooks:.
"""

from __future__ import annotations

from mkdocs.utils import normalize_url

LIBRARY = "javascripts/vendor/mermaid-11.17.2.min.js"
DIAGRAM = '<pre class="mermaid">'


def with_library(html: str, address: str) -> str:
    """The page with the library before the first script after its diagrams, or as it is without diagram."""
    if DIAGRAM not in html:
        return html
    first = html.index("<script", html.index(DIAGRAM))
    return f'{html[:first]}<script src="{address}"></script>\n{html[first:]}'


def on_post_page(output, page, **kwargs):
    return with_library(output, normalize_url(LIBRARY, page))
