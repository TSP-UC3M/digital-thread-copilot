"""Unit tests of the hook that marks the pages without translation (scripts/untranslated_hook.py)."""

import importlib.util
import pathlib
import types

import pytest

SCRIPT = pathlib.Path(__file__).parents[2] / "scripts" / "untranslated_hook.py"


@pytest.fixture(scope="module")
def hook():
    spec = importlib.util.spec_from_file_location("untranslated_hook", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


PAGE = "<h1>Title</h1><p>Text</p>"


def show(hook, source, language):
    page = types.SimpleNamespace(file=types.SimpleNamespace(abs_src_path=source))
    config = types.SimpleNamespace(theme={"language": language})
    return hook.on_page_content(PAGE, page=page, config=config)


@pytest.mark.parametrize(("language", "word"), [("fr", "anglais"), ("es", "inglés")])
def test_a_page_without_translation_is_announced_and_marked_as_english(hook, language, word):
    title, _, content = show(hook, "docs/quality.md", language).partition("</h1>")
    note, _, text = content.partition('<div lang="en">')
    assert title == '<h1 lang="en">Title'
    assert word in note
    assert "data-search-exclude" in note
    assert "<p>Text</p>" in text


@pytest.mark.parametrize(("source", "language"), [("docs/team.fr.md", "fr"), ("docs/team.md", "en")])
def test_a_page_in_the_language_of_the_site_does_not_change(hook, source, language):
    assert show(hook, source, language) == PAGE
