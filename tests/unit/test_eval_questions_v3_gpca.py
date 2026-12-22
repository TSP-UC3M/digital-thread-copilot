"""Checks of the version 3 questions on the grown pump case study (plan step V3-4a).

The file eval/questions-v3-gpca.yaml follows eval/questions.schema.json with documented changes: the case study
"gpca-xl" and its reference links data/gpca-xl/gold-links.csv, 40 questions with the identifiers G01 to G40, the
author code "AI", and the reviewer "FL". Every reference answer is computed again here
from data/gpca-xl/gold-links.csv with the rules of eval/questions.yaml.
"""

import collections
import copy
import csv
import hashlib
import importlib.util
import json
import pathlib
import re

import pytest
import yaml
from jsonschema import Draft7Validator

ROOT = pathlib.Path(__file__).resolve().parents[2]
SOURCE = ROOT / "eval" / "questions-v3-gpca.yaml"
REVIEWED_SHA256 = "7bb55f596cbc8b6281b1dabf1465da65709c2030ca6f2880c71128d8fb43c987"
FROZEN = ROOT / "eval" / "questions.yaml"
EARLIER = [FROZEN, ROOT / "eval" / "questions-heldout.yaml", ROOT / "eval" / "questions-xl.yaml"]
SCHEMA = ROOT / "eval" / "questions.schema.json"
FOLDER = ROOT / "data" / "gpca-xl"
LINKS = FOLDER / "gold-links.csv"
spec = importlib.util.spec_from_file_location("check_gold_links", ROOT / "scripts" / "check_gold_links.py")
check_gold_links = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check_gold_links)

IDS = [f"G{n:02d}" for n in range(1, 41)]
KINDS = {"traceability": 13, "impact": 14, "coverage": 13}
# A count, a list over a set, or a filter over all the requirements, model elements or test cases.
AGGREGATE = {
    "G06", "G07", "G08", "G09", "G10", "G11", "G12", "G13", "G19", "G25", "G26",
    "G30", "G32", "G33", "G34", "G35", "G36", "G37", "G38", "G39",
}  # fmt: skip
# The answer needs a first list, then a property or the links of each of its items.
SEVERAL_STEPS = {
    "G06", "G07", "G11", "G13", "G18", "G19", "G22", "G25", "G28", "G29",
    "G30", "G31", "G32", "G33", "G34", "G35", "G36", "G37", "G39", "G40",
}  # fmt: skip


def ids_in(text: str) -> list[str]:
    """Identifiers written in the text of a question."""
    return re.findall(r"GPCA-(?:R|ME|T)\d+", text)


def closure(links: dict[str, set[str]], start: str) -> set[str]:
    """Everything reached from start through the links, start excluded."""
    seen, todo = set(), [start]
    while todo:
        for item in links[todo.pop()] - seen:
            seen.add(item)
            todo.append(item)
    return seen - {start}


class Graph:
    """Links of data/gpca-xl/gold-links.csv and the rules of eval/questions.yaml."""

    def __init__(self, rows: list[dict[str, str]], ids: set[str]) -> None:
        self.satisfies = collections.defaultdict(set)  # element -> requirements
        self.satisfied_by = collections.defaultdict(set)  # requirement -> elements
        self.verifies = collections.defaultdict(set)  # test case -> requirements
        self.verified_by = collections.defaultdict(set)  # requirement -> test cases
        self.dependents = collections.defaultdict(set)  # B -> every A such that A depends-on B
        self.dependencies = collections.defaultdict(set)  # A -> every B such that A depends-on B
        self.requirements = {i for i in ids if i.startswith("GPCA-R")}
        self.elements = {i for i in ids if i.startswith("GPCA-ME")}
        for row in rows:
            source, relation, target = row["source_id"], row["relation"], row["target_id"]
            if relation == "satisfies":
                self.satisfies[source].add(target)
                self.satisfied_by[target].add(source)
            elif relation == "verifies":
                self.verifies[source].add(target)
                self.verified_by[target].add(source)
            else:
                self.dependents[target].add(source)
                self.dependencies[source].add(target)
        self.untested = {r for r in self.requirements if not self.verified_by[r]}

    def upstream(self, start: str) -> set[str]:
        """Everything that depends on start, directly or indirectly (rule 1), start excluded."""
        return closure(self.dependents, start)

    def downstream(self, start: str) -> set[str]:
        """Everything start depends on, directly or indirectly, start excluded."""
        return closure(self.dependencies, start)

    def affected(self, element: str) -> set[str]:
        """Rule 2: requirements of the element and of its dependents, then the requirements depending on them."""
        direct = self.requirements_of({element} | self.upstream(element))
        return direct | {d for r in direct for d in self.upstream(r)}

    def requirements_of(self, elements: set[str]) -> set[str]:
        return {r for e in elements for r in self.satisfies[e]}

    def tests_of(self, requirements: set[str]) -> set[str]:
        """Rule 3: the test cases that verify the requirements."""
        return {t for r in requirements for t in self.verified_by[r]}

    def elements_of(self, requirements: set[str]) -> set[str]:
        return {e for r in requirements for e in self.satisfied_by[r]}

    def tested(self, requirements: set[str], low: int, high: int = 1000) -> set[str]:
        """The requirements verified by at least low and at most high test cases."""
        return {r for r in requirements if low <= len(self.verified_by[r]) <= high}


def with_tests(g: Graph, required: set[str]) -> tuple[set[str], set[str]]:
    """Requirements chosen by their number of tests; witnesses: these tests (as Q16, Q20, H10)."""
    return required, g.tests_of(required)


def rerun_after(g: Graph, element: str) -> tuple[set[str], set[str]]:
    """Test cases to re-run when an element changes; witnesses: the path (as X09)."""
    affected = g.affected(element)
    return g.tests_of(affected), g.upstream(element) | affected


def to_review(g: Graph, requirement: str) -> tuple[set[str], set[str]]:
    """Rule 4, elements to review when a requirement changes; witnesses: the path (as X12)."""
    dependents = g.upstream(requirement)
    required = g.elements_of({requirement} | dependents)
    return required, dependents | {d for e in required for d in g.upstream(e)} - required


def largest_dependents(g: Graph) -> tuple[set[str], set[str]]:
    sizes = {r: len(g.upstream(r)) for r in g.requirements}
    required = {r for r, size in sizes.items() if size == max(sizes.values())}
    return required, {d for r in required for d in g.upstream(r)} - required


def both_impacted(g: Graph, first: str, second: str) -> tuple[set[str], set[str]]:
    """Requirements impacted by two changes; witnesses: the elements and requirements on the paths."""
    one, two = g.affected(first), g.affected(second)
    required = one & two
    path = {r for r in one | two if g.upstream(r) & required}
    return required, (g.upstream(first) | g.upstream(second) | path) - required


def reference(graph: Graph, qid: str) -> tuple[set[str], set[str]]:
    """Required and acceptable identifiers of each question, derived from the links."""
    g = graph
    if qid == "G01":
        return g.verified_by["GPCA-R28"], set()
    if qid == "G02":
        return g.satisfied_by["GPCA-R48"], set()
    if qid == "G03":
        return g.satisfies["GPCA-ME21"], set()
    if qid == "G04":
        return g.verifies["GPCA-T15"], set()
    if qid == "G05":
        return g.satisfies["GPCA-ME02"] & g.satisfies["GPCA-ME26"], set()
    if qid == "G06":  # witnesses: the requirements of the test case
        return g.elements_of(g.verifies["GPCA-T15"]), g.verifies["GPCA-T15"]
    if qid == "G07":  # witnesses: the requirements of the element
        return g.tests_of(g.satisfies["GPCA-ME28"]), g.satisfies["GPCA-ME28"]
    if qid == "G08":  # witnesses: the requirement of each element
        required = {e for e in g.elements if len(g.satisfies[e]) == 1}
        return required, g.requirements_of(required)
    if qid == "G09":  # witnesses: the requirements verified
        required = {t for t, requirements in g.verifies.items() if len(requirements) > 1}
        return required, {r for t in required for r in g.verifies[t]}
    if qid == "G10":  # witnesses: the element of each requirement
        required = {r for r in g.requirements if len(g.satisfied_by[r]) == 1}
        return required, g.elements_of(required)
    if qid == "G11":  # witnesses: the shared requirements
        return g.elements_of(g.satisfies["GPCA-ME30"]) - {"GPCA-ME30"}, g.satisfies["GPCA-ME30"]
    if qid == "G12":
        return g.satisfies["GPCA-ME26"], set()
    if qid == "G13":  # witnesses: the direct dependents
        return g.tests_of(g.dependents["GPCA-R44"]), g.dependents["GPCA-R44"]
    if qid == "G14":
        return g.upstream("GPCA-ME28"), set()
    if qid == "G15":
        return g.upstream("GPCA-ME26"), set()
    if qid == "G16":
        return g.upstream("GPCA-R41"), set()
    if qid == "G17":  # witnesses: the elements on the path
        return g.affected("GPCA-ME22"), g.upstream("GPCA-ME22")
    if qid == "G18":
        return rerun_after(g, "GPCA-ME21")
    if qid == "G19":
        return rerun_after(g, "GPCA-ME14")
    if qid == "G20":
        return to_review(g, "GPCA-R16")
    if qid == "G21":
        return to_review(g, "GPCA-R29")
    if qid == "G22":  # witnesses: the dependent requirements
        return g.tests_of({"GPCA-R14"} | g.upstream("GPCA-R14")), g.upstream("GPCA-R14")
    if qid == "G23":
        return g.downstream("GPCA-R60"), set()
    if qid == "G24":
        return g.downstream("GPCA-ME24"), set()
    if qid == "G25":
        return both_impacted(g, "GPCA-ME03", "GPCA-ME14")
    if qid == "G26":  # witnesses: the requirements counted
        return largest_dependents(g)
    if qid == "G27":  # witnesses: the elements on the path
        return g.affected("GPCA-ME08"), g.upstream("GPCA-ME08")
    if qid == "G28":
        return g.satisfies["GPCA-ME06"] & g.untested, set()
    if qid == "G29":
        return g.satisfies["GPCA-ME22"] & g.untested, set()
    if qid == "G30":
        return with_tests(g, g.tested(g.satisfies["GPCA-ME28"], 1, 1))
    if qid == "G31":
        return with_tests(g, g.tested(g.satisfies["GPCA-ME04"], 2))
    if qid == "G32":  # witnesses: the requirements of these elements
        required = {e for e in g.elements if g.satisfies[e] and not g.satisfies[e] & g.untested}
        return required, g.requirements_of(required)
    if qid == "G33":  # witnesses: the test cases and the elements counted
        required = {r for r in g.tested(g.requirements, 2) if len(g.satisfied_by[r]) >= 3}
        return required, g.tests_of(required) | g.elements_of(required)
    if qid == "G34":  # witnesses: the elements counted
        required = {r for r in g.untested if len(g.satisfied_by[r]) >= 3}
        return required, g.elements_of(required)
    if qid == "G35":  # witnesses: the untested requirements and the test cases
        required = {r for r in g.requirements - g.untested if g.dependencies[r] & g.untested}
        untested = {d for r in required for d in g.dependencies[r] & g.untested}
        return required, untested | g.tests_of(required)
    if qid == "G36":  # witnesses: the elements on the path
        return g.affected("GPCA-ME28") & g.untested, g.upstream("GPCA-ME28")
    if qid == "G37":
        return with_tests(g, g.tested(g.upstream("GPCA-R53"), 1, 1))
    if qid == "G38":
        return {e for e in g.elements if not g.satisfies[e]}, set()
    if qid == "G39":  # witnesses: the untested requirements of these elements
        required = {e for e in g.elements if len(g.satisfies[e] & g.untested) >= 2}
        return required, g.requirements_of(required) & g.untested
    if qid == "G40":
        return with_tests(g, g.tested(g.satisfies["GPCA-ME19"], 1, 1))
    raise KeyError(qid)


@pytest.fixture(scope="module")
def document():
    return yaml.safe_load(SOURCE.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def questions(document):
    return document["questions"]


@pytest.fixture(scope="module")
def case_study_ids():
    return set(check_gold_links.expected_links(FOLDER)[0])


@pytest.fixture(scope="module")
def graph(case_study_ids):
    with LINKS.open(encoding="utf-8", newline="") as file:
        return Graph(list(csv.DictReader(file)), case_study_ids)


@pytest.fixture(scope="module")
def validator():
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    questions = schema["properties"]["questions"]
    questions["minItems"] = questions["maxItems"] = len(IDS)
    item = questions["items"]
    schema["properties"]["case_study"]["const"] = "gpca-xl"
    schema["properties"]["reference_links"]["const"] = "data/gpca-xl/gold-links.csv"
    item["properties"]["id"]["pattern"] = "^G[0-9]{2}$"
    item["properties"]["author"]["pattern"] = "^AI$"
    item["properties"]["reviewer"]["pattern"] = "^FL$"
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


def test_enough_aggregate_and_chained_questions():
    assert len(AGGREGATE) >= 12 and set(IDS) >= AGGREGATE
    assert len(SEVERAL_STEPS) >= 12 and set(IDS) >= SEVERAL_STEPS


def test_every_identifier_exists_in_the_case_study(questions, case_study_ids):
    cited = [(q["id"], i) for q in questions for i in q["required"] + q["acceptable"] + ids_in(q["text"])]
    assert [pair for pair in cited if pair[1] not in case_study_ids] == []


def test_required_and_acceptable_do_not_overlap(questions):
    assert [q["id"] for q in questions if set(q["required"]) & set(q["acceptable"])] == []


def test_subject_of_a_question_is_not_listed(questions):
    """An identifier of the text is neutral in the metrics (decision of 2026-12-03), so it is never listed."""
    listed = [(q["id"], i) for q in questions for i in ids_in(q["text"]) if i in q["required"] + q["acceptable"]]
    assert listed == []


def test_reviewer_is_not_the_author(questions):
    assert [q["id"] for q in questions if q["reviewer"] == q["author"]] == []


@pytest.mark.parametrize("qid", IDS)
def test_reference_answer_matches_the_links(questions, graph, qid):
    question = {q["id"]: q for q in questions}[qid]
    assert (set(question["required"]), set(question["acceptable"])) == reference(graph, qid)


def test_no_question_repeats_an_earlier_or_another_one(questions):
    texts = [q["text"].lower() for q in questions]
    for path in EARLIER:
        texts += [q["text"].lower() for q in yaml.safe_load(path.read_text(encoding="utf-8"))["questions"]]
    assert [text for text, count in collections.Counter(texts).items() if count > 1] == []


def test_reference_links_are_those_of_the_grown_case_study(document):
    assert (ROOT / document["reference_links"]) == LINKS
    assert check_gold_links.main(["--folder", "data/gpca-xl"]) == 0


def test_schema_refuses_an_earlier_identifier(document, validator):
    broken = copy.deepcopy(document)
    broken["questions"][0]["id"] = "X01"
    assert not validator.is_valid(broken)


def test_the_reviewed_questions_do_not_change():
    """Frozen after the review of 2026-12-22; line ends are read as LF, as on every machine."""
    assert hashlib.sha256(SOURCE.read_bytes().replace(b"\r\n", b"\n")).hexdigest() == REVIEWED_SHA256
