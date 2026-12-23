"""MkDocs hook: say that a page has no translation, on the French and Spanish sites.

The generated pages, the state of the art and the AI usage exist in English only (ADR-0019), and the plugin
i18n shows them as they are on the other sites. The hook adds a note in the language of the reader above such a
page, and marks its content as English, so that a screen reader pronounces it in the right language. The page
source is not modified.

Declared in mkdocs.yml under hooks:.
"""

from __future__ import annotations

NOTES = {
    "fr": "Cette page existe seulement en anglais.",
    "es": "Esta página solo existe en inglés.",
}


def is_translated(source: str, language: str) -> bool:
    return source.endswith(f".{language}.md")


def mark(html: str, language: str) -> str:
    note = f'<div class="admonition note"><p class="admonition-title">{NOTES[language]}</p></div>'
    return f'{note}\n<div lang="en">\n{html}\n</div>'


def on_page_content(html, page, config, **kwargs):
    language = str(config.theme["language"])
    if language not in NOTES or is_translated(page.file.abs_src_path or "", language):
        return html
    return mark(html, language)
