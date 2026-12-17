"""Checks of the held-out reference questions of version 2 (plan step A4, docs/evaluation-protocol.md).

The held-out file follows eval/questions.schema.json with four documented changes: 4 to 10 questions instead of
exactly 20, identifiers H01 to H10 so that they never clash with Q01 to Q20, the author code "AI", and the
reviewer "pending FL" until the review. Every reference answer is computed again here from
data/gpca/gold-links.csv with the rules of eval/questions.yaml.
"""

import collections
import copy
import csv
import importlib.util
import json
import pathlib

import pytest
import yaml
from jsonschema import Draft7Validator

ROOT = pathlib.Path(__file__).resolve().parents[2]
SOURCE = ROOT / "eval" / "questions-heldout.yaml"
FROZEN = ROOT / "eval" / "questions.yaml"
SCHEMA = ROOT / "eval" / "questions.schema.json"
LINKS = ROOT / "data" / "gpca" / "gold-links.csv"
spec = importlib.util.spec_from_file_location("check_gold_links", ROOT / "scripts" / "check_gold_links.py")
check_gold_links = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check_gold_links)

AGGREGATE = {"H03", "H04", "H05", "H06", "H08", "H09", "H10"}


class Graph:
    """Links of data/gpca/gold-links.csv and the rules of eval/questions.yaml."""

    def __init__(self, rows: list[dict[str, str]]) -> None:
        self.satisfies = collections.defaultdict(set)  # element -> requirements
        self.satisfied_by = collections.defaultdict(set)  # requirement -> elements
        self.verified_by = collections.defaultdict(set)  # requirement -> test cases
        self.dependents = collections.defaultdict(set)  # B -> every A such that A depends-on B
        self.requirements = set()
        self.elements = set()
        for row in rows:
            source, relation, target = row["source_id"], row["relation"], row["target_id"]
            if relation == "satisfies":
                self.satisfies[source].add(target)
                self.satisfied_by[target].add(source)
                self.elements.add(source)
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
        return seen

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


def reference(graph: Graph, qid: str) -> tuple[set[str], set[str]]:
    """Required and acceptable identifiers of each held-out question, derived from the links."""
    g = graph
    if qid == "H01":  # test cases of GPCA-R06
        return g.verified_by["GPCA-R06"], set()
    if qid == "H02":  # elements satisfying GPCA-R03
        return g.satisfied_by["GPCA-R03"], set()
    if qid == "H03":  # element satisfying the most requirements; witnesses: the requirements counted
        counts = {e: len(g.satisfies[e]) for e in g.elements}
        top, second = sorted(set(counts.values()), reverse=True)[:2]
        best = {e for e, n in counts.items() if n == top}
        runners = {e for e, n in counts.items() if n == second}
        return best, runners | {r for e in best | runners for r in g.satisfies[e]}
    if qid == "H04":  # test cases of the requirements satisfied by GPCA-ME04
        return g.tests_of(g.satisfies["GPCA-ME04"]), g.satisfies["GPCA-ME04"]
    if qid == "H05":  # test cases to re-run when GPCA-ME06 changes
        affected = g.requirements_affected_by_element("GPCA-ME06")
        return g.tests_of(affected), g.upstream("GPCA-ME06") | affected
    if qid == "H06":  # requirements impacted when GPCA-ME10 changes
        return g.requirements_affected_by_element("GPCA-ME10"), g.upstream("GPCA-ME10")
    if qid == "H07":  # elements to review when GPCA-R08 changes
        required = g.elements_to_review("GPCA-R08")
        on_path = {d for e in required for d in g.upstream(e)} - required
        return required, g.upstream("GPCA-R08") | on_path
    if qid == "H08":  # elements satisfying at least one untested requirement
        untested = g.untested()
        return {e for r in untested for e in g.satisfied_by[r]}, untested
    if qid == "H09":  # test cases of the requirements satisfied by GPCA-ME05
        return g.tests_of(g.satisfies["GPCA-ME05"]), g.satisfies["GPCA-ME05"]
    if qid == "H10":  # requirements of GPCA-ME09 verified by exactly one test
        exactly_one = {r for r in g.satisfies["GPCA-ME09"] if len(g.verified_by[r]) == 1}
        return exactly_one, g.tests_of(exactly_one)
    raise KeyError(qid)


@pytest.fixture(scope="module")
def document():
    return yaml.safe_load(SOURCE.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def questions(document):
    return document["questions"]


@pytest.fixture(scope="module")
def graph():
    with LINKS.open(encoding="utf-8", newline="") as file:
        return Graph(list(csv.DictReader(file)))


@pytest.fixture(scope="module")
def validator():
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    item = schema["properties"]["questions"]["items"]
    schema["properties"]["questions"]["minItems"] = 4
    schema["properties"]["questions"]["maxItems"] = 10
    item["properties"]["id"]["pattern"] = "^H[0-9]{2}$"
    item["properties"]["author"]["pattern"] = "^AI$"
    item["properties"]["reviewer"]["pattern"] = "^(pending )?[A-Z]{2}$"
    Draft7Validator.check_schema(schema)
    return Draft7Validator(schema)


def test_heldout_questions_validate_against_the_schema(document, validator):
    errors = [f"{list(error.path)}: {error.message}" for error in validator.iter_errors(document)]
    assert errors == []


def test_rules_are_those_of_the_frozen_questions(document):
    frozen = yaml.safe_load(FROZEN.read_text(encoding="utf-8"))
    assert document["rules"] == frozen["rules"]


def test_identifiers_in_order(questions):
    assert [q["id"] for q in questions] == [f"H{n:02d}" for n in range(1, len(questions) + 1)]


def test_every_kind_and_two_aggregate_questions(questions):
    assert {q["kind"] for q in questions} == {"traceability", "impact", "coverage"}
    assert len(AGGREGATE & {q["id"] for q in questions}) >= 2


def test_every_identifier_exists_in_the_case_study(questions):
    ids, _ = check_gold_links.expected_links()
    unknown = [(q["id"], i) for q in questions for i in q["required"] + q["acceptable"] if i not in ids]
    assert unknown == []


def test_required_and_acceptable_do_not_overlap(questions):
    assert [q["id"] for q in questions if set(q["required"]) & set(q["acceptable"])] == []


def test_reviewer_is_not_the_author(questions):
    assert [q["id"] for q in questions if q["reviewer"].removeprefix("pending ") == q["author"]] == []


@pytest.mark.parametrize("qid", [f"H{n:02d}" for n in range(1, 11)])
def test_reference_answer_matches_the_links(questions, graph, qid):
    question = {q["id"]: q for q in questions}[qid]
    required, acceptable = reference(graph, qid)
    assert (set(question["required"]), set(question["acceptable"])) == (required, acceptable)


def test_no_question_repeats_a_frozen_question(questions):
    frozen = yaml.safe_load(FROZEN.read_text(encoding="utf-8"))["questions"]
    texts = {q["text"].lower() for q in frozen}
    answers = {(q["kind"], frozenset(q["required"])) for q in frozen}
    assert [q["id"] for q in questions if q["text"].lower() in texts] == []
    assert [q["id"] for q in questions if (q["kind"], frozenset(q["required"])) in answers] == []


def test_schema_refuses_an_eleventh_question(document, validator):
    broken = copy.deepcopy(document)
    broken["questions"] += [broken["questions"][0]] * (11 - len(broken["questions"]))
    assert not validator.is_valid(broken)


def test_schema_refuses_a_frozen_identifier(document, validator):
    broken = copy.deepcopy(document)
    broken["questions"][0]["id"] = "Q01"
    assert not validator.is_valid(broken)
