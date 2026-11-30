"""Unit tests of the index of identifiers of the state of the art (decision SOA-IDX).

scripts/sota_index.py writes docs/01-state-of-the-art/identifiers.md; scripts/sota_links_hook.py links the mentions of
docs/01-state-of-the-art/index.md to it at build time.
"""

import importlib.util
import pathlib
import re
import types

SCRIPTS = pathlib.Path(__file__).resolve().parents[2] / "scripts"


def _load(name):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


sota_index = _load("sota_index")
hook = _load("sota_links_hook")
KNOWN = {"R12": "A case study", "SB015": "Impact analysis", "M1": "PRISMA 2020"}


def _page():
    return sota_index.PAGE.read_text(encoding="utf-8")


def _index_page():
    return sota_index.INDEX_PAGE.read_text(encoding="utf-8")


def test_index_is_up_to_date():
    assert sota_index.main(["--check"]) == 0, "run python scripts/sota_index.py"


def test_every_cited_identifier_has_a_row():
    rows = set(re.findall(r'<a id="id-[a-z0-9]+"></a>([A-Z]+\d+)', _index_page()))
    assert sota_index.cited_identifiers(_page()) <= rows


def test_anchors_are_unique():
    anchors = re.findall(r'<a id="(id-[a-z0-9]+)"></a>', _index_page())
    assert len(anchors) == len(set(anchors))


def test_every_row_has_a_title_and_a_final_decision():
    for key, row in sota_index.index_rows().items():
        assert row["title"] and row["decision"], key


def test_index_lists_every_record_of_the_review():
    keys = set(sota_index.index_rows())
    assert {f"R{n:02d}" for n in range(1, 54)} <= keys
    assert {f"C{n:02d}" for n in range(1, 28)} <= keys
    assert {f"SB{n:03d}" for n in range(1, 149)} <= keys
    assert {"WEB01", "WEB02", "WEB03", "WEB04"} <= keys


def test_hook_links_plain_mentions_with_the_title():
    linked = hook.link_identifiers("R12 was excluded; see SB015 and [M1].", KNOWN)
    assert '[R12](identifiers.md#id-r12 "A case study")' in linked
    assert '[SB015](identifiers.md#id-sb015 "Impact analysis")' in linked
    assert '[[M1](identifiers.md#id-m1 "PRISMA 2020")]' in linked


def test_hook_leaves_headings_code_links_and_urls_unchanged():
    markdown = "\n".join(
        [
            "## R12 in a heading",
            "Inline `R12` code and a link [R12](reading-notes/R12.md).",
            "```",
            "R12 in a fence",
            "```",
            'A URL https://example.org/R12 and an <a id="R12"></a> tag.',
        ]
    )
    assert hook.link_identifiers(markdown, KNOWN) == markdown


def test_hook_leaves_unknown_identifiers_unchanged():
    markdown = "R99 is unknown."
    assert hook.link_identifiers(markdown, KNOWN) == markdown


def test_hook_only_changes_the_state_of_the_art_page():
    other = types.SimpleNamespace(file=types.SimpleNamespace(src_uri="03-requirements.md"))
    assert hook.on_page_markdown("R12", page=other) == "R12"
    page = types.SimpleNamespace(file=types.SimpleNamespace(src_uri="01-state-of-the-art/index.md"))
    assert hook.on_page_markdown("R12", page=page).startswith("[R12](identifiers.md#id-r12 ")


def test_short_title_is_cut_at_a_word():
    title = sota_index.short_title("word " * 30)
    assert len(title) <= sota_index.HOVER_LENGTH + 3
    assert title.endswith("word...")
