"""Tests of scripts/v2_pages_hook.py: pages of version 2 in teal (V2-TEAL), of version 3 in bordeaux (V3-BORDEAUX)."""

import importlib.util
import pathlib
from types import SimpleNamespace

SCRIPT = pathlib.Path(__file__).resolve().parents[2] / "scripts" / "v2_pages_hook.py"
spec = importlib.util.spec_from_file_location("v2_pages_hook", SCRIPT)
v2_pages_hook = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v2_pages_hook)


def page(meta):
    return SimpleNamespace(meta=meta)


def test_a_v2_page_is_wrapped_in_the_v2_class():
    html = v2_pages_hook.on_page_content("<p>New</p>", page({"status": "v2"}))
    assert html.startswith('<div class="v2">')
    assert "<p>New</p>" in html
    assert html.endswith("</div>")


def test_a_v3_page_is_wrapped_in_the_v3_class_only():
    html = v2_pages_hook.on_page_content("<p>New</p>", page({"status": "v3"}))
    assert html.startswith('<div class="v3">')
    assert "<p>New</p>" in html
    assert 'class="v2"' not in html


def test_a_page_without_status_is_unchanged():
    assert v2_pages_hook.on_page_content("<p>Old</p>", page({})) == "<p>Old</p>"


def test_a_decision_record_status_is_not_v2():
    assert v2_pages_hook.on_page_content("<p>ADR</p>", page({"status": "accepted"})) == "<p>ADR</p>"
