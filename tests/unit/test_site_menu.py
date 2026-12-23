"""The menu of the site stays simple and complete (STANDARDS.md, Q3)."""

import pathlib

import pytest
import yaml

ROOT = pathlib.Path(__file__).resolve().parents[2]


class Loader(yaml.SafeLoader):
    """SafeLoader that reads mkdocs.yml, whose `!!python/name:` tags are of no use here."""


Loader.add_multi_constructor("tag:yaml.org,2002:python/", lambda loader, suffix, node: None)
CONFIG = yaml.load((ROOT / "mkdocs.yml").read_text(encoding="utf-8"), Loader)


def entries(items, level=1):
    """Every (level, label, page) of the menu; the page of a section is None."""
    for item in items:
        label, value = next(iter(item.items())) if isinstance(item, dict) else (None, item)
        yield level, label, value if isinstance(value, str) else None
        if isinstance(value, list):
            yield from entries(value, level + 1)


MENU = list(entries(CONFIG["nav"]))


def test_the_menu_has_at_most_seven_entries_and_three_levels():
    assert len(CONFIG["nav"]) <= 7
    assert max(level for level, _, _ in MENU) <= 3


def test_every_page_is_in_the_menu_once():
    pages = [page for _, _, page in MENU if page]
    docs = ROOT / "docs"
    written = {path.relative_to(docs).as_posix() for path in docs.rglob("*.md")}
    assert sorted(pages) == sorted(name for name in written if not name.endswith((".fr.md", ".es.md")))


@pytest.mark.parametrize("locale", ["fr", "es"])
def test_every_label_is_translated(locale):
    languages = next(plugin["i18n"] for plugin in CONFIG["plugins"] if "i18n" in plugin)["languages"]
    translations = next(entry for entry in languages if entry["locale"] == locale)["nav_translations"]
    labels = {label for _, label, _ in MENU if label and not label.startswith("ADR-")}
    same_word = {"Sprint 1", "Sprint 2", "Sprint 3"} | ({"Ingestion", "Agent"} if locale == "fr" else set())
    assert labels - set(translations) == same_word
    assert set(translations) <= labels, "a translation of a label that is no longer in the menu"
