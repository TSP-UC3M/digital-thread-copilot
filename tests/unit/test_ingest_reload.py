"""Re-ingestion when an artifact changes (plan step X6, FR-ING-04): hash of the input files, and the working copy of
the web chat that follows the case study before each question and each draft."""

import logging
import shutil
from pathlib import Path

import pytest

from digital_thread_copilot.__main__ import GPCA, CaseStudyCopy, case_study_files
from digital_thread_copilot.core.tools import ToolError, call
from digital_thread_copilot.ingest.pipeline import MISSING, IngestError, content_hash, file_hash

REQUIREMENTS = Path("requirements.yaml")
TEST_CASES = Path("tests") / "test-cases.yaml"
OLD_TEXT = "While the pump is in OFF mode, the pump shall deliver no drug (output flow rate equal to zero)."
NEW_TEXT = "While the pump is in OFF mode, the pump shall deliver no drug and show no flow rate."
NEW_TEST_CASE = """  - id: "GPCA-T13"
    title: "Test added in the repository"
    verifies: ["GPCA-R12"]
    given: "The pump is in IDLE mode."
    when: "The clinician starts the infusion."
    then: "The pump enters BASAL mode."
"""


class NoModel:
    name = "none"

    async def run(self, question, system, tools, invoke):
        raise AssertionError("re-ingestion needs no model")


@pytest.fixture
def case_study(tmp_path):
    """A copy of `data/gpca` that the tests edit as an engineer edits the repository; `data/gpca` stays as it is."""
    source = tmp_path / "repository" / "gpca"
    shutil.copytree(GPCA, source, ignore=shutil.ignore_patterns("__pycache__"))
    return source


@pytest.fixture
def chat_copy(case_study, tmp_path):
    return CaseStudyCopy(tmp_path / "chat" / "gpca", NoModel(), source=case_study)


def edit(path: Path, old: str, new: str) -> None:
    text = path.read_text(encoding="utf-8")
    assert old in text
    path.write_text(text.replace(old, new, 1), encoding="utf-8")


def append(path: Path, text: str) -> None:
    path.write_text(path.read_text(encoding="utf-8") + text, encoding="utf-8")


def text_of(copy: CaseStudyCopy, requirement: str) -> str:
    return call(copy.repository, "trace", {"id": requirement})["artifact"]["text"]


def cases_of(copy: CaseStudyCopy, requirement: str) -> str:
    return str(call(copy.repository, "test_results", {"id": requirement}))


def test_the_hash_changes_when_a_file_is_edited_added_or_removed(tmp_path):
    first, second = tmp_path / "a.yaml", tmp_path / "b.yaml"
    first.write_text("a: 1\n", encoding="utf-8")
    before = content_hash([first, second])

    assert file_hash(second) == MISSING
    assert content_hash([first, second]) == before, "the same files give the same hash"
    second.write_text("b: 1\n", encoding="utf-8")
    added = content_hash([first, second])
    assert added != before
    first.write_text("a: 2\n", encoding="utf-8")
    assert content_hash([first, second]) not in (before, added)
    assert content_hash([first]) != content_hash([second]), "the name counts, not only the bytes"


def test_the_files_of_a_case_study_leave_out_python_bytecode(case_study):
    cache = case_study / "reference_model" / "__pycache__"
    cache.mkdir(exist_ok=True)
    (cache / "runner.cpython-312.pyc").write_bytes(b"\0")

    names = case_study_files(case_study)

    assert REQUIREMENTS in names and TEST_CASES in names
    assert not [name for name in names if "__pycache__" in name.parts]


@pytest.mark.req("FR-ING-04")
def test_nothing_is_ingested_again_while_no_file_changes(chat_copy):
    graph = chat_copy.repository

    assert not chat_copy.refresh()
    assert not chat_copy.refresh()
    assert chat_copy.repository is graph


@pytest.mark.req("FR-ING-04")
def test_a_requirement_edited_in_the_case_study_is_seen_by_the_next_check(case_study, chat_copy):
    assert text_of(chat_copy, "GPCA-R01") == OLD_TEXT

    edit(case_study / REQUIREMENTS, OLD_TEXT, NEW_TEXT)

    assert chat_copy.refresh()
    assert text_of(chat_copy, "GPCA-R01") == NEW_TEXT
    assert (chat_copy.folder / REQUIREMENTS).read_bytes() == (case_study / REQUIREMENTS).read_bytes()
    assert not chat_copy.refresh(), "ingested once per change"


@pytest.mark.req("FR-ING-04")
def test_a_draft_follows_the_case_study_without_a_manual_step(case_study, chat_copy):
    assert chat_copy.draft("GPCA-R12").artifact == "GPCA-T13"

    append(case_study / TEST_CASES, NEW_TEST_CASE)

    with pytest.raises(ToolError, match="already verified by GPCA-T13"):
        chat_copy.draft("GPCA-R12")
    assert chat_copy.draft("GPCA-R10").artifact == "GPCA-T14"


def test_a_file_edited_in_the_working_copy_is_ingested_again(chat_copy):
    edit(chat_copy.folder / REQUIREMENTS, OLD_TEXT, NEW_TEXT)

    assert chat_copy.refresh()
    assert text_of(chat_copy, "GPCA-R01") == NEW_TEXT


def test_a_file_added_to_the_case_study_is_copied(case_study, chat_copy):
    (case_study / "notes.md").write_text("A note.\n", encoding="utf-8")

    assert chat_copy.refresh()
    assert (chat_copy.folder / "notes.md").read_text(encoding="utf-8") == "A note.\n"


def test_a_confirmed_write_is_kept_when_the_case_study_changes_the_same_file(case_study, chat_copy, caplog):
    assert chat_copy.decide(chat_copy.draft("GPCA-R12"), confirmed=True)
    written = (chat_copy.folder / TEST_CASES).read_bytes()
    append(case_study / TEST_CASES, NEW_TEST_CASE.replace("GPCA-T13", "GPCA-T20").replace("R12", "R10"))
    edit(case_study / REQUIREMENTS, OLD_TEXT, NEW_TEXT)

    with caplog.at_level(logging.WARNING):
        assert chat_copy.refresh()
        chat_copy.refresh()

    assert (chat_copy.folder / TEST_CASES).read_bytes() == written, "the confirmed write is not lost"
    assert "GPCA-T13" in cases_of(chat_copy, "GPCA-R12") and "GPCA-T20" not in cases_of(chat_copy, "GPCA-R10")
    assert text_of(chat_copy, "GPCA-R01") == NEW_TEXT, "the other files still follow the case study"
    conflicts = [record for record in caplog.records if "the copy is kept" in record.getMessage()]
    assert len(conflicts) == 1, "the conflict is logged once"


def test_a_broken_change_keeps_the_last_graph_until_it_is_fixed(case_study, chat_copy):
    graph = chat_copy.repository
    edit(case_study / REQUIREMENTS, 'id: "GPCA-R01"', 'id: "R01"')

    with pytest.raises(IngestError):
        chat_copy.refresh()
    assert chat_copy.repository is graph
    with pytest.raises(IngestError):
        chat_copy.refresh()

    edit(case_study / REQUIREMENTS, 'id: "R01"', 'id: "GPCA-R01"')
    edit(case_study / REQUIREMENTS, OLD_TEXT, NEW_TEXT)
    assert chat_copy.refresh()
    assert text_of(chat_copy, "GPCA-R01") == NEW_TEXT


def test_the_case_study_of_the_repository_is_never_written(chat_copy):
    before = {name: file_hash(GPCA / name) for name in case_study_files(GPCA)}
    edit(chat_copy.folder / REQUIREMENTS, OLD_TEXT, NEW_TEXT)

    chat_copy.refresh()

    assert {name: file_hash(GPCA / name) for name in case_study_files(GPCA)} == before


def test_a_file_removed_from_the_case_study_is_removed_from_the_copy(case_study, chat_copy):
    (case_study / "notes.md").write_text("A note.\n", encoding="utf-8")
    chat_copy.refresh()
    (case_study / "notes.md").unlink()

    assert chat_copy.refresh()
    assert not (chat_copy.folder / "notes.md").exists()


def test_the_same_change_on_both_sides_is_no_conflict(case_study, chat_copy, caplog):
    edit(chat_copy.folder / REQUIREMENTS, OLD_TEXT, NEW_TEXT)
    edit(case_study / REQUIREMENTS, OLD_TEXT, NEW_TEXT)

    with caplog.at_level(logging.WARNING):
        assert chat_copy.refresh()
    edit(case_study / REQUIREMENTS, NEW_TEXT, OLD_TEXT)
    assert chat_copy.refresh(), "the next change of the case study is followed again"

    assert text_of(chat_copy, "GPCA-R01") == OLD_TEXT
    assert not [record for record in caplog.records if "the copy is kept" in record.getMessage()]
