"""MkDocs hook: say that a page has no translation, on the French and Spanish sites.

The generated pages, the state of the art and the AI usage exist in English only (ADR-0019), and the plugin
i18n shows them as they are on the other sites. The hook adds a note in the language of the reader under the
title of such a page, and marks its content as English, so that a screen reader pronounces it in the right
language. The page source is not modified.

Declared in mkdocs.yml under hooks:, before v2_pages_hook.py, which wraps the whole page.
"""

from __future__ import annotations

NOTES = {
    "fr": "Cette page existe seulement en anglais.",
    "es": "Esta página solo existe en inglés.",
}


def is_translated(source: str, language: str) -> bool:
    return source.endswith(f".{language}.md")


def mark(html: str, language: str) -> str:
    """The note goes under the title: anything before it would give the page a second entry in the search index."""
    note = f'<div class="admonition note" data-search-exclude><p class="admonition-title">{NOTES[language]}</p></div>'
    title, end, content = html.partition("</h1>")
    return f'{title.replace("<h1", '<h1 lang="en"', 1)}{end}\n{note}\n<div lang="en">\n{content}\n</div>'


def on_page_content(html, page, config, **kwargs):
    language = str(config.theme["language"])
    if language not in NOTES or is_translated(page.file.abs_src_path or "", language):
        return html
    return mark(html, language)
