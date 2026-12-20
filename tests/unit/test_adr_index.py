"""Unit tests of scripts/build_adr_index.py: the index of decision records is up to date and every
record is in the navigation of mkdocs.yml."""

import importlib.util
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("build_adr_index", ROOT / "scripts" / "build_adr_index.py")
build_adr_index = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build_adr_index)


def test_index_is_up_to_date_and_every_record_is_in_the_nav(monkeypatch):
    monkeypatch.chdir(ROOT)
    assert build_adr_index.main(["--check"]) == 0, "run python scripts/build_adr_index.py and update the nav"


def test_a_record_missing_from_the_nav_is_reported(monkeypatch, tmp_path):
    monkeypatch.chdir(ROOT)
    nav = tmp_path / "mkdocs.yml"
    nav.write_text("nav:\n  - Decisions:\n      - adr/index.md\n", encoding="utf-8")
    monkeypatch.setattr(build_adr_index, "MKDOCS", nav)
    assert "0000-use-madr.md" in build_adr_index.missing_from_nav()
    assert build_adr_index.main(["--check"]) == 1


def test_translations_are_not_records(monkeypatch):
    monkeypatch.chdir(ROOT)
    names = [path.name for path in build_adr_index.records()]
    assert "0000-use-madr.md" in names
    assert not [name for name in names if name.endswith((".fr.md", ".es.md"))]
