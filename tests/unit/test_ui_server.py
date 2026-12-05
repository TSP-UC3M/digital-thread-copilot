"""Look of the web chat (decision DEMO-VIS): welcome text, logo, favicon and theme in the Chainlit folder."""

import json
import xml.etree.ElementTree as ElementTree

from digital_thread_copilot.ui import assets, render, server


def test_prepare_writes_the_welcome_text_and_the_public_files(tmp_path):
    server.prepare(tmp_path)

    assert render.ARTIFACTS_PAGE in (tmp_path / "chainlit.md").read_text(encoding="utf-8")
    public = tmp_path / "public"
    assert sorted(path.name for path in public.iterdir()) == sorted(assets.PUBLIC_FILES)
    for name in ("logo_light.svg", "logo_dark.svg", "favicon.svg"):
        assert ElementTree.fromstring((public / name).read_text(encoding="utf-8")).tag.endswith("svg")
    theme = json.loads((public / "theme.json").read_text(encoding="utf-8"))
    assert set(theme["variables"]) == {"light", "dark"}


def test_prepare_can_run_twice_on_the_same_folder(tmp_path):
    server.prepare(tmp_path)
    server.prepare(tmp_path)

    assert (tmp_path / "public" / "theme.json").exists()


def test_every_kind_of_artifact_has_a_colour_and_a_label():
    assert set(assets.KIND_COLOURS) == set(assets.KIND_LABELS)
    assert {"model_element", "requirement", "test_case", "test_result"} <= set(assets.KIND_COLOURS)


def test_the_welcome_text_has_no_line_break_inside_a_paragraph(tmp_path):
    server.prepare(tmp_path)

    paragraphs = (tmp_path / "chainlit.md").read_text(encoding="utf-8").strip().split("\n\n")
    assert all("\n" not in paragraph for paragraph in paragraphs), "Chainlit shows every line break"
