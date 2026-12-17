"""Unit tests of scripts/ontology_page.py: the page docs/04-ontology.md is up to date (plan steps E1, E2)."""

import importlib.util
import pathlib

SCRIPT = pathlib.Path(__file__).resolve().parents[2] / "scripts" / "ontology_page.py"
spec = importlib.util.spec_from_file_location("ontology_page", SCRIPT)
ontology_page = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ontology_page)


def test_page_is_up_to_date():
    assert ontology_page.main(["--check"]) == 0, "run python scripts/ontology_page.py"


def test_page_maps_at_least_five_terms_to_oslc():
    assert len(ontology_page.oslc_mapping(ontology_page.load())) >= 5


def test_page_lists_every_competency_question():
    page = ontology_page.render()
    assert page.count("```sparql") == len(ontology_page.questions()) == 10


def test_only_the_questions_added_for_version_2_are_marked():
    page = ontology_page.render()
    marked = [title for title, _, v2 in ontology_page.questions() if v2]
    assert [title.split(" ", 1)[0] for title in marked] == ["CQ06", "CQ07", "CQ08", "CQ09", "CQ10"]
    for title, query, v2 in ontology_page.questions():
        assert (f"### {title} {{ .v2 }}" in page) is v2
        assert ontology_page.V2_MARK not in query


def test_unknown_argument_prints_the_usage(capsys):
    assert ontology_page.main(["--unknown"]) == 2
    assert "ontology_page.py" in capsys.readouterr().out


def test_page_lists_a_rule_for_each_shape_target():
    targets = {target for target, _, _ in ontology_page.shape_rules()}
    assert {"`dtc:Requirement`", "`dtc:ModelElement`", "`dtc:TestCase`", "`dtc:TestResult`"} <= targets


def test_only_the_terms_added_for_version_2_are_marked():
    graph = ontology_page.load()
    assert ontology_page.v2_terms(graph) == {"`dtc:RequirementUsage`", "`dtc:hasPort`", "`dtc:usageOf`"}
    page = ontology_page.render()
    for line in page.splitlines():
        if line.startswith("| ") and "`dtc:" in line:
            assert ('class="v2"' in line) is any(term in line for term in ontology_page.v2_terms(graph)), line
