"""Unit tests: the fonts and the diagram library of the site are served by the site itself."""

import importlib.util
import pathlib
import re

ROOT = pathlib.Path(__file__).parents[2]
SCRIPT = ROOT / "scripts" / "mermaid_hook.py"

spec = importlib.util.spec_from_file_location("mermaid_hook", SCRIPT)
hook = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hook)


def test_every_font_of_the_style_sheet_is_in_the_repository():
    sheet = ROOT / "docs" / "stylesheets" / "fonts.css"
    addresses = re.findall(r'url\("([^"]+)"\)', sheet.read_text(encoding="utf-8"))
    assert addresses
    for address in addresses:
        assert (sheet.parent / address).resolve().is_file(), address


def test_the_theme_does_not_ask_google_for_fonts():
    assert "\n  font: false\n" in (ROOT / "mkdocs.yml").read_text(encoding="utf-8")


def test_the_diagram_library_is_in_the_repository():
    assert (ROOT / "docs" / hook.LIBRARY).is_file()


def test_the_library_comes_after_the_diagram_and_before_the_theme():
    page = f'<head><script>a</script></head>{hook.DIAGRAM}</pre><script src="bundle.js"></script>'
    html = hook.with_library(page, "../x.js")
    assert html.index(hook.DIAGRAM) < html.index('src="../x.js"') < html.index("bundle.js")


def test_a_page_without_diagram_does_not_load_the_library():
    page = '<body><script src="bundle.js"></script></body>'
    assert hook.with_library(page, "../x.js") == page
