"""Checks of the version 3 questions on the car lights case study (plan step V3-4b).

The file eval/questions-v3-car.yaml follows eval/questions.schema.json with documented changes: the case study
"car" and its reference links data/car/gold-links.csv, 40 questions with the identifiers V01 to V40, the author
code "AI", and the reviewer "FL". Every reference answer is computed again here from the
text of the question and data/car/gold-links.csv, with the rules of eval/questions.yaml.
"""

import collections
import csv
import hashlib
import importlib.util
import json
import re
from pathlib import Path

import pytest
import yaml
from jsonschema import Draft7Validator

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "eval" / "questions-v3-car.yaml"
REVIEWED_SHA256 = "97906fcae731db81fb5e5db69ed0d3f168080359d4ac48f7d9d2a7fa64ca25aa"
FROZEN = ROOT / "eval" / "questions.yaml"
SCHEMA = ROOT / "eval" / "questions.schema.json"
FOLDER = ROOT / "data" / "car"
KINDS = {"traceability": 13, "impact": 14, "coverage": 13}
LONGEST = 15
IDENTIFIER = r"CAR-(?:R|ME|T)\d{2}"
spec = importlib.util.spec_from_file_location("check_gold_links", ROOT / "scripts" / "check_gold_links.py")
check_gold_links = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check_gold_links)


class Links:
    """Pairs of artifacts, one set per relation; "all_depends" also holds the pairs linked through others."""

    def __init__(self):
        with (FOLDER / "gold-links.csv").open(encoding="utf-8", newline="") as file:
            rows = list(csv.DictReader(file))
        pairs = collections.defaultdict(set)
        for row in rows:
            pairs[row["relation"]].add((row["source_id"], row["target_id"]))
        self.satisfies, self.verifies, self.depends = pairs["satisfies"], pairs["verifies"], pairs["depends-on"]
        self.ids = set(check_gold_links.expected_links(FOLDER)[0])
        self.R = {i for i in self.ids if i.startswith("CAR-R")}
        self.ME = {i for i in self.ids if i.startswith("CAR-ME")}
        self.T = {i for i in self.ids if i.startswith("CAR-T")}
        self.count_t = collections.Counter(r for _, r in self.verifies)
        self.count_me = collections.Counter(r for _, r in self.satisfies)
        self.count_r = collections.Counter(e for e, _ in self.satisfies)
        self.untested = {r for r in self.R if not self.count_t[r]}
        self.all_depends = set(self.depends)
        while more := {(a, d) for a, b in self.all_depends for c, d in self.depends if b == c} - self.all_depends:
            self.all_depends |= more

    def reqs(self, elements):
        return {r for e, r in self.satisfies if e in elements}

    def elements(self, reqs):
        return {e for e, r in self.satisfies if r in reqs}

    def tests(self, reqs):
        return {t for t, r in self.verifies if r in reqs}

    def verified(self, tests):
        return {r for t, r in self.verifies if t in tests}

    def direct(self, item):
        return {a for a, b in self.depends if b == item}

    def after(self, items):
        """What depends on one of the items, directly or indirectly (rule 1)."""
        return {a for a, b in self.all_depends if b in items}

    def before(self, item):
        return {b for a, b in self.all_depends if a == item}

    def impacted(self, element):
        """Rule 2: requirements of the element and of its dependents, then the requirements depending on them."""
        direct = self.reqs(self.after({element}) | {element})
        return direct | self.after(direct)

    def reviewed(self, requirement):
        """Rule 4: elements of the requirement and of those that depend on it; witnesses: the path."""
        required = self.elements(self.after({requirement}) | {requirement})
        return required, self.after({requirement}) | self.after(required)

    def rerun(self, element):
        """Rule 3: test cases of the impacted requirements; witnesses: the path."""
        return self.tests(self.impacted(element)), self.after({element}) | self.impacted(element)

    def both(self, a, b):
        required = self.impacted(a) & self.impacted(b)
        path = {r for r in self.impacted(a) | self.impacted(b) if self.after({r}) & required}
        return required, self.after({a}) | self.after({b}) | path

    def with_tests(self, reqs, low, high=1000):
        """The requirements that have a given number of test cases; witnesses: these test cases."""
        required = {r for r in reqs if low <= self.count_t[r] <= high}
        return required, self.tests(required)

    def most_dependents(self):
        sizes = {r: len(self.after({r})) for r in self.R}
        required = {r for r in self.R if sizes[r] == max(sizes.values())}
        return required, self.after(required)


def with_requirements(g, elements):
    return elements, g.reqs(elements)


# Text of a question, with {} for each artifact it names, and its required and acceptable identifiers.
RULES = {
    "Which test cases verify requirement {}?": lambda g, a: (g.tests({a}), set()),
    "Which model elements satisfy {}?": lambda g, a: (g.elements({a}), set()),
    "Which requirements does {} satisfy?": lambda g, a: (g.reqs({a}), set()),
    "Which requirements does {} verify?": lambda g, a: (g.verified({a}), set()),
    "Which requirements are satisfied by both {} and {}?": lambda g, a, b: (g.reqs({a}) & g.reqs({b}), set()),
    "Which model elements satisfy a requirement verified by {}?": lambda g, a: (
        g.elements(g.verified({a})),
        g.verified({a}),
    ),
    "Which test cases verify a requirement satisfied by {}?": lambda g, a: (g.tests(g.reqs({a})), g.reqs({a})),
    "Which model elements satisfy exactly one requirement?": lambda g: with_requirements(
        g, {e for e in g.ME if g.count_r[e] == 1}
    ),
    "Which test cases verify more than one requirement?": lambda g: (
        several := {t for t in g.T if len(g.verified({t})) > 1},
        g.verified(several),
    ),
    "Which requirements are satisfied by exactly one model element?": lambda g: (
        one := {r for r in g.R if g.count_me[r] == 1},
        g.elements(one),
    ),
    "Which other model elements satisfy at least one of the requirements that {} satisfies?": lambda g, a: (
        g.elements(g.reqs({a})) - {a},
        g.reqs({a}),
    ),
    "How many requirements does {} satisfy? List them.": lambda g, a: (g.reqs({a}), set()),
    "Which test cases verify a requirement that depends directly on {}?": lambda g, a: (
        g.tests(g.direct(a)),
        g.direct(a),
    ),
    "Which model elements are affected, directly or indirectly, if {} changes?": lambda g, a: (g.after({a}), set()),
    "Which model elements depend, directly or indirectly, on {}?": lambda g, a: (g.after({a}), set()),
    "Which requirements depend, directly or indirectly, on {}?": lambda g, a: (g.after({a}), set()),
    "Which requirements are impacted, directly or indirectly, if {} changes?": lambda g, a: (
        g.impacted(a),
        g.after({a}),
    ),
    "Which test cases must be re-run, directly or indirectly, if {} changes?": Links.rerun,
    "How many test cases must be re-run, directly or indirectly, if {} changes? List them.": Links.rerun,
    "Which model elements must be reviewed, directly or indirectly, if {} changes?": Links.reviewed,
    "Which test cases verify {} or a requirement that depends on it, directly or indirectly?": lambda g, a: (
        g.tests(g.after({a}) | {a}),
        g.after({a}),
    ),
    "On which requirements does {} depend, directly or indirectly?": lambda g, a: (g.before(a), set()),
    "On which model elements does {} depend, directly or indirectly?": lambda g, a: (g.before(a), set()),
    "Which requirements are impacted, directly or indirectly, both if {} changes and if {} changes?": Links.both,
    "Which requirement has the largest number of other requirements that depend on it, directly or indirectly?": (
        Links.most_dependents
    ),
    "Which requirements satisfied by {} have no test?": lambda g, a: (g.reqs({a}) & g.untested, set()),
    "Which requirements satisfied by {} are not verified by any test case?": lambda g, a: (
        g.reqs({a}) & g.untested,
        set(),
    ),
    "How many requirements satisfied by {} are verified by exactly one test case? List them.": lambda g, a: (
        g.with_tests(g.reqs({a}), 1, 1)
    ),
    "Which requirements satisfied by {} are verified by more than one test case?": lambda g, a: g.with_tests(
        g.reqs({a}), 2
    ),
    "Which model elements satisfy three or more requirements and have a test for every requirement they satisfy?": (
        lambda g: with_requirements(g, {e for e in g.ME if g.count_r[e] > 2 and not g.reqs({e}) & g.untested})
    ),
    "Which requirements are verified by more than one test case and satisfied by three or more model elements?": (
        lambda g: (
            found := {r for r in g.R if g.count_t[r] > 1 and g.count_me[r] > 2},
            g.tests(found) | g.elements(found),
        )
    ),
    "Which untested requirements are satisfied by exactly one model element?": lambda g: (
        one := {r for r in g.untested if g.count_me[r] == 1},
        g.elements(one),
    ),
    "Which requirements that have a test depend directly on a requirement that has no test?": lambda g: (
        found := {a for a, b in g.depends if b in g.untested} - g.untested,
        g.tests(found) | {b for a, b in g.depends if a in found and b in g.untested},
    ),
    "Which untested requirements are impacted, directly or indirectly, if {} changes?": lambda g, a: (
        g.impacted(a) & g.untested,
        g.after({a}),
    ),
    "How many of the requirements that depend, directly or indirectly, on {} are verified by exactly one test case? "
    "List them.": lambda g, a: g.with_tests(g.after({a}), 1, 1),
    "Which model elements do not satisfy any requirement?": lambda g: ({e for e in g.ME if not g.count_r[e]}, set()),
    "Which model elements satisfy two or more requirements that have no test?": lambda g: (
        found := {e for e in g.ME if len(g.reqs({e}) & g.untested) > 1},
        g.reqs(found) & g.untested,
    ),
    "Which requirements satisfied by {} are verified by exactly one test case?": lambda g, a: g.with_tests(
        g.reqs({a}), 1, 1
    ),
}


def named(text):
    return re.findall(IDENTIFIER, text)


@pytest.fixture(scope="module")
def links():
    return Links()


@pytest.fixture(scope="module")
def document():
    return yaml.safe_load(SOURCE.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def questions(document):
    return document["questions"]


def test_questions_validate_against_the_schema(document):
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    questions = schema["properties"]["questions"]
    questions["minItems"] = questions["maxItems"] = sum(KINDS.values())
    item = questions["items"]["properties"]
    schema["properties"]["case_study"]["const"] = "car"
    schema["properties"]["reference_links"]["const"] = "data/car/gold-links.csv"
    item["id"]["pattern"] = "^V[0-9]{2}$"
    item["author"]["pattern"] = "^AI$"
    item["reviewer"]["pattern"] = "^FL$"
    for field in ("required", "acceptable"):
        item[field]["items"]["pattern"] = f"^{IDENTIFIER}$"
    assert [f"{list(e.path)}: {e.message}" for e in Draft7Validator(schema).iter_errors(document)] == []


def test_identifiers_kinds_and_rules(document, questions):
    assert [q["id"] for q in questions] == [f"V{n:02d}" for n in range(1, 41)]
    assert collections.Counter(q["kind"] for q in questions) == KINDS
    assert document["rules"] == yaml.safe_load(FROZEN.read_text(encoding="utf-8"))["rules"]


def test_reference_answers_match_the_links(links, questions):
    different = []
    for q in questions:
        subjects = named(q["text"])
        required, acceptable = RULES[re.sub(IDENTIFIER, "{}", q["text"])](links, *subjects)
        if (set(q["required"]), set(q["acceptable"])) != (required, acceptable - required - set(subjects)):
            different.append(q["id"])
    assert different == []


def test_answers_are_short_and_name_known_artifacts_only(links, questions):
    assert [q["id"] for q in questions if not 1 <= len(q["required"]) <= LONGEST] == []
    cited = {i for q in questions for i in q["required"] + q["acceptable"] + named(q["text"])}
    assert cited - links.ids == set()


def test_subject_of_a_question_is_not_listed(questions):
    """An identifier of the text is neutral in the metrics (decision of 2026-12-03), so it is never listed."""
    assert [q["id"] for q in questions if set(named(q["text"])) & {*q["required"], *q["acceptable"]}] == []


def test_every_question_is_different(questions):
    assert len({q["text"] for q in questions}) == len(questions)


def test_reference_links_are_checked():
    assert check_gold_links.main(["--folder", "data/car"]) == 0


def test_the_reviewed_questions_do_not_change():
    """Frozen after the review of 2026-12-22; line ends are read as LF, as on every machine."""
    assert hashlib.sha256(SOURCE.read_bytes().replace(b"\r\n", b"\n")).hexdigest() == REVIEWED_SHA256
