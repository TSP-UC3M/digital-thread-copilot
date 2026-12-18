"""Checks of the reference questions of the grown case study (plan step B5, docs/evaluation/v2-scale-protocol.md).

The file eval/questions-xl.yaml follows eval/questions.schema.json with five documented changes: the case study
"gpca-xl" and its reference links data/gpca-xl/gold-links.csv, identifiers X01 to X20 so that they never clash
with Q01 to Q20 or H01 to H10, the author code "AI", and the reviewer "pending FL" until the review. Every
reference answer is computed again here from data/gpca-xl/gold-links.csv with the rules of eval/questions.yaml.
"""

import collections
import copy
import csv
import importlib.util
import json
import pathlib
import re

import pytest
import yaml
from jsonschema import Draft7Validator

ROOT = pathlib.Path(__file__).resolve().parents[2]
SOURCE = ROOT / "eval" / "questions-xl.yaml"
FROZEN = ROOT / "eval" / "questions.yaml"
SCHEMA = ROOT / "eval" / "questions.schema.json"
FOLDER = ROOT / "data" / "gpca-xl"
LINKS = FOLDER / "gold-links.csv"
V1_LINKS = ROOT / "data" / "gpca" / "gold-links.csv"
spec = importlib.util.spec_from_file_location("check_gold_links", ROOT / "scripts" / "check_gold_links.py")
check_gold_links = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check_gold_links)

IDS = [f"X{n:02d}" for n in range(1, 21)]
KINDS = {"traceability": 7, "impact": 7, "coverage": 6}
AGGREGATE = {"X06", "X07", "X09", "X13", "X15", "X17", "X18", "X20"}


def ids_in(text: str) -> list[str]:
    """Identifiers written in the text of a question (pattern of the agent)."""
    return re.findall(r"GPCA-(?:R|ME|T)\d+", text)


def read_links(path: pathlib.Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


class Graph:
    """Links of data/gpca-xl/gold-links.csv and the rules of eval/questions.yaml."""

    def __init__(self, rows: list[dict[str, str]]) -> None:
        self.satisfies = collections.defaultdict(set)  # element -> requirements
        self.satisfied_by = collections.defaultdict(set)  # requirement -> elements
        self.verified_by = collections.defaultdict(set)  # requirement -> test cases
        self.dependents = collections.defaultdict(set)  # B -> every A such that A depends-on B
        self.requirements = set()
        for row in rows:
            source, relation, target = row["source_id"], row["relation"], row["target_id"]
            if relation == "satisfies":
                self.satisfies[source].add(target)
                self.satisfied_by[target].add(source)
                self.requirements.add(target)
            elif relation == "verifies":
                self.verified_by[target].add(source)
                self.requirements.add(target)
            else:
                self.dependents[target].add(source)

    def upstream(self, start: str) -> set[str]:
        """Everything that depends on start, directly or indirectly (rule 1), start excluded."""
        seen, todo = set(), [start]
        while todo:
            for item in self.dependents[todo.pop()] - seen:
                seen.add(item)
                todo.append(item)
        return seen - {start}

    def requirements_affected_by_element(self, element: str) -> set[str]:
        """Rule 2: requirements of the element and of its dependents, then the requirements depending on them."""
        direct = {r for e in {element} | self.upstream(element) for r in self.satisfies[e]}
        return direct | {d for r in direct for d in self.upstream(r)}

    def tests_of(self, requirements: set[str]) -> set[str]:
        """Rule 3: the test cases that verify the requirements."""
        return {t for r in requirements for t in self.verified_by[r]}

    def elements_to_review(self, requirement: str) -> set[str]:
        """Rule 4: elements satisfying the requirement or a requirement that depends on it."""
        return {e for r in {requirement} | self.upstream(requirement) for e in self.satisfied_by[r]}

    def untested(self) -> set[str]:
        return {r for r in self.requirements if not self.verified_by[r]}

    def tested_more_than_once(self, requirements: set[str]) -> set[str]:
        return {r for r in requirements if len(self.verified_by[r]) > 1}


def reference(graph: Graph, qid: str) -> tuple[set[str], set[str]]:
    """Required and acceptable identifiers of each question, derived from the links."""
    g = graph
    if qid == "X01":  # test cases of GPCA-R16
        return g.verified_by["GPCA-R16"], set()
    if qid == "X02":  # elements satisfying GPCA-R25
        return g.satisfied_by["GPCA-R25"], set()
    if qid == "X03":  # requirements of GPCA-ME30
        return g.satisfies["GPCA-ME30"], set()
    if qid == "X04":  # requirement verified by GPCA-T40
        return {r for r, tests in g.verified_by.items() if "GPCA-T40" in tests}, set()
    if qid == "X05":  # requirements of GPCA-ME04
        return g.satisfies["GPCA-ME04"], set()
    if qid == "X06":  # test cases of the requirements of GPCA-ME03; witnesses: those requirements
        return g.tests_of(g.satisfies["GPCA-ME03"]), g.satisfies["GPCA-ME03"]
    if qid == "X07":  # requirements satisfied by four or more elements; witnesses: the elements counted
        required = {r for r in g.requirements if len(g.satisfied_by[r]) >= 4}
        return required, {e for r in required for e in g.satisfied_by[r]}
    if qid == "X08":  # elements affected when GPCA-ME22 changes
        return g.upstream("GPCA-ME22"), set()
    if qid == "X09":  # test cases to re-run when GPCA-ME29 changes
        affected = g.requirements_affected_by_element("GPCA-ME29")
        return g.tests_of(affected), g.upstream("GPCA-ME29") | affected
    if qid == "X10":  # requirements depending on GPCA-R53
        return g.upstream("GPCA-R53"), set()
    if qid == "X11":  # requirements depending on GPCA-R06
        return g.upstream("GPCA-R06"), set()
    if qid == "X12":  # elements to review when GPCA-R44 changes
        required = g.elements_to_review("GPCA-R44")
        on_path = {d for e in required for d in g.upstream(e)} - required
        return required, g.upstream("GPCA-R44") | on_path
    if qid == "X13":  # requirements impacted when GPCA-ME21 changes
        return g.requirements_affected_by_element("GPCA-ME21"), g.upstream("GPCA-ME21")
    if qid == "X14":  # test cases impacted when GPCA-ME30 changes
        affected = g.requirements_affected_by_element("GPCA-ME30")
        return g.tests_of(affected), g.upstream("GPCA-ME30") | affected
    if qid == "X15":  # requirements without a test
        return g.untested(), set()
    if qid == "X16":  # untested requirements of GPCA-ME02
        return g.satisfies["GPCA-ME02"] & g.untested(), set()
    if qid == "X17":  # untested requirements another requirement depends on; witnesses: the direct dependents
        required = {r for r in g.untested() if g.dependents[r]}
        return required, {d for r in required for d in g.dependents[r]} - required
    if qid == "X18":  # requirements verified by more than one test; witnesses: their test cases
        required = g.tested_more_than_once(g.requirements)
        return required, g.tests_of(required)
    if qid == "X19":  # untested requirements of GPCA-ME23
        return g.satisfies["GPCA-ME23"] & g.untested(), set()
    if qid == "X20":  # requirements of GPCA-ME05 verified by more than one test; witnesses: their test cases
        required = g.tested_more_than_once(g.satisfies["GPCA-ME05"])
        return required, g.tests_of(required)
    raise KeyError(qid)


@pytest.fixture(scope="module")
def document():
    return yaml.safe_load(SOURCE.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def questions(document):
    return document["questions"]


@pytest.fixture(scope="module")
def graph():
    return Graph(read_links(LINKS))


@pytest.fixture(scope="module")
def validator():
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    item = schema["properties"]["questions"]["items"]
    schema["properties"]["case_study"]["const"] = "gpca-xl"
    schema["properties"]["reference_links"]["const"] = "data/gpca-xl/gold-links.csv"
    item["properties"]["id"]["pattern"] = "^X[0-9]{2}$"
    item["properties"]["author"]["pattern"] = "^AI$"
    item["properties"]["reviewer"]["pattern"] = "^(pending )?[A-Z]{2}$"
    Draft7Validator.check_schema(schema)
    return Draft7Validator(schema)


def test_questions_validate_against_the_schema(document, validator):
    errors = [f"{list(error.path)}: {error.message}" for error in validator.iter_errors(document)]
    assert errors == []


def test_rules_are_those_of_the_frozen_questions(document):
    frozen = yaml.safe_load(FROZEN.read_text(encoding="utf-8"))
    assert document["rules"] == frozen["rules"]


def test_identifiers_in_order(questions):
    assert [q["id"] for q in questions] == IDS


def test_kinds_as_in_the_plan(questions):
    assert collections.Counter(q["kind"] for q in questions) == KINDS


def test_at_least_three_aggregate_questions(questions):
    assert len(AGGREGATE & {q["id"] for q in questions}) >= 3


def test_at_least_six_questions_need_both_parts_of_the_case_study(questions):
    """The answer (required identifiers and subject) cites artifacts of v1 and of the grown part."""
    v1 = {i for row in read_links(V1_LINKS) for i in (row["source_id"], row["target_id"])}
    both = []
    for q in questions:
        cited = set(q["required"]) | set(ids_in(q["text"]))
        if cited & v1 and cited - v1:
            both.append(q["id"])
    assert len(both) >= 6, both


def test_every_identifier_exists_in_the_case_study(questions):
    ids, _ = check_gold_links.expected_links(FOLDER)
    unknown = [(q["id"], i) for q in questions for i in q["required"] + q["acceptable"] if i not in ids]
    unknown += [(q["id"], i) for q in questions for i in ids_in(q["text"]) if i not in ids]
    assert unknown == []


def test_required_and_acceptable_do_not_overlap(questions):
    assert [q["id"] for q in questions if set(q["required"]) & set(q["acceptable"])] == []


def test_subject_of_a_question_is_not_listed(questions):
    """An identifier of the text is neutral in the metrics (decision of 2026-12-03), so it is never listed."""
    listed = [(q["id"], i) for q in questions for i in ids_in(q["text"]) if i in q["required"] + q["acceptable"]]
    assert listed == []


def test_reviewer_is_not_the_author(questions):
    assert [q["id"] for q in questions if q["reviewer"].removeprefix("pending ") == q["author"]] == []


@pytest.mark.parametrize("qid", IDS)
def test_reference_answer_matches_the_links(questions, graph, qid):
    question = {q["id"]: q for q in questions}[qid]
    required, acceptable = reference(graph, qid)
    assert (set(question["required"]), set(question["acceptable"])) == (required, acceptable)


def test_no_question_repeats_a_frozen_text(questions):
    frozen = yaml.safe_load(FROZEN.read_text(encoding="utf-8"))["questions"]
    texts = {q["text"].lower() for q in frozen}
    assert [q["id"] for q in questions if q["text"].lower() in texts] == []


def test_reference_links_are_those_of_the_grown_case_study(document):
    assert (ROOT / document["reference_links"]) == LINKS
    assert check_gold_links.main(["--folder", "data/gpca-xl"]) == 0


def test_schema_refuses_a_frozen_identifier(document, validator):
    broken = copy.deepcopy(document)
    broken["questions"][0]["id"] = "Q01"
    assert not validator.is_valid(broken)


def test_schema_refuses_the_v1_case_study(document, validator):
    broken = copy.deepcopy(document)
    broken["reference_links"] = "data/gpca/gold-links.csv"
    assert not validator.is_valid(broken)
