"""Checks of the version 3 questions on the large generated threads (plan step V3-4).

eval/questions-v3-plant.yaml (L01 to L40, data/plant-1008) and eval/questions-v3-plant-240.yaml (M01 to M40,
data/plant-240) follow eval/questions.schema.json with documented changes: case study and reference links, 40
questions, identifiers, author code "AI" and reviewer "FL". The reference answers are
computed again here from the text of each question, without the code of scripts/generate_plant_questions.py.
"""

import collections
import csv
import hashlib
import importlib.util
import json
import re
import sys
from pathlib import Path

import pytest
import yaml
from jsonschema import Draft7Validator

ROOT = Path(__file__).resolve().parents[2]
FROZEN = ROOT / "eval" / "questions.yaml"
SCHEMA = ROOT / "eval" / "questions.schema.json"
SIZES = {"plant-1008": ("L", "questions-v3-plant.yaml", 21), "plant-240": ("M", "questions-v3-plant-240.yaml", 5)}
REVIEWED_SHA256 = {
    "questions-v3-plant.yaml": "35ceb6f902683c2cad8d22c2022546bc9169fa2988b73b0f6dae3f2ae04f5e03",
    "questions-v3-plant-240.yaml": "14b10ba55dc4ba0437fd6e016ba0ef0e4e5ef2132a57a863490f35e87ebf2a9e",
}
KINDS = {"traceability": 13, "impact": 14, "coverage": 13}
LONGEST = 15
IDENTIFIER = r"PLANT-(?:R\d{4}|ME\d{3}|T\d{4})"


def load_script(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


generator = load_script("generate_plant_questions")


class Links:
    """Pairs of artifacts, one set per relation, and the pairs of elements linked through others."""

    def __init__(self, name):
        with (ROOT / "data" / name / "gold-links.csv").open(encoding="utf-8", newline="") as file:
            rows = list(csv.DictReader(file))
        pairs = collections.defaultdict(set)
        for row in rows:
            pairs[row["relation"]].add((row["source_id"], row["target_id"]))
        self.satisfies, self.verifies, self.depends = pairs["satisfies"], pairs["verifies"], pairs["depends-on"]
        files = [path for path in (ROOT / "data" / name).rglob("*") if path.suffix in (".yaml", ".sysml")]
        self.ids = {i for path in files for i in re.findall(IDENTIFIER, path.read_text(encoding="utf-8"))}
        self.R = {i for i in self.ids if i.startswith("PLANT-R")}
        self.ME = {i for i in self.ids if i.startswith("PLANT-ME")}
        self.T = {i for i in self.ids if i.startswith("PLANT-T")}
        self.count_t = collections.Counter(r for _, r in self.verifies)
        self.count_me = collections.Counter(r for _, r in self.satisfies)
        self.count_r = collections.Counter(e for e, _ in self.satisfies)
        self.untested = {r for r in self.R if not self.count_t[r]}
        self.without_test = collections.Counter(e for e, r in self.satisfies if r in self.untested)
        self.all_depends = set(self.depends)
        while more := self._longer() - self.all_depends:
            self.all_depends |= more

    def _longer(self):
        targets = collections.defaultdict(set)
        for a, b in self.depends:
            targets[a].add(b)
        return {(a, c) for a, b in self.all_depends for c in targets[b]}

    def reqs(self, elements):
        return {r for e, r in self.satisfies if e in elements}

    def elements(self, reqs):
        return {e for e, r in self.satisfies if r in reqs}

    def tests(self, reqs):
        return {t for t, r in self.verifies if r in reqs}

    def direct(self, element):
        return {a for a, b in self.depends if b == element}

    def affected(self, element):
        return {a for a, b in self.all_depends if b == element}

    def impacted(self, element):
        return self.reqs(self.affected(element) | {element})

    def once(self, reqs):
        return {r for r in reqs if self.count_t[r] == 1}

    def leading_to(self, elements, required):
        """Elements of a set on which a required one depends."""
        return {b for a, b in self.all_depends if a in required and b in elements}


# Text of a question, with {} for each artifact it names, and its required and acceptable identifiers.
RULES = {
    "Which test cases verify requirement {}?": lambda g, a: (g.tests({a}), set()),
    "Which model elements satisfy {}?": lambda g, a: (g.elements({a}), set()),
    "Which requirements does {} satisfy?": lambda g, a: (g.reqs({a}), set()),
    "Which requirements does {} verify?": lambda g, a: ({r for t, r in g.verifies if t == a}, set()),
    "Which requirements are satisfied by both {} and {}?": lambda g, a, b: (g.reqs({a}) & g.reqs({b}), set()),
    "Which model elements satisfy a requirement verified by {}?": lambda g, a: (
        g.elements({r for t, r in g.verifies if t == a}),
        {r for t, r in g.verifies if t == a},
    ),
    "Which test cases verify a requirement satisfied by {}?": lambda g, a: (g.tests(g.reqs({a})), g.reqs({a})),
    "Which model elements satisfy exactly one requirement?": lambda g: (
        one := {e for e in g.ME if g.count_r[e] == 1},
        g.reqs(one),
    ),
    "Which requirements are verified by four or more test cases?": lambda g: (
        many := {r for r in g.R if g.count_t[r] > 3},
        g.tests(many),
    ),
    "Which model elements satisfy five or more requirements?": lambda g: (
        many := {e for e in g.ME if g.count_r[e] > 4},
        g.reqs(many),
    ),
    "Which other model elements satisfy at least one of the requirements that {} satisfies?": lambda g, a: (
        g.elements(g.reqs({a})) - {a},
        g.reqs({a}),
    ),
    "How many requirements does {} satisfy? List them.": lambda g, a: (g.reqs({a}), set()),
    "Which test cases verify a requirement satisfied by both {} and {}?": lambda g, a, b: (
        g.tests(g.reqs({a}) & g.reqs({b})),
        g.reqs({a}) & g.reqs({b}),
    ),
    "Which model elements are affected, directly or indirectly, if {} changes?": lambda g, a: (g.affected(a), set()),
    "Which model elements depend, directly or indirectly, on {}?": lambda g, a: (g.affected(a), set()),
    "Which model elements depend directly on {}?": lambda g, a: (g.direct(a), set()),
    "Which requirements are impacted, directly or indirectly, if {} changes?": lambda g, a: (
        g.impacted(a),
        g.affected(a),
    ),
    "Which test cases must be re-run, directly or indirectly, if {} changes?": lambda g, a: (
        g.tests(g.impacted(a)),
        g.affected(a) | g.impacted(a),
    ),
    "How many test cases must be re-run, directly or indirectly, if {} changes? List them.": lambda g, a: (
        g.tests(g.impacted(a)),
        g.affected(a) | g.impacted(a),
    ),
    "On which model elements does {} depend, directly or indirectly?": lambda g, a: (
        {b for x, b in g.all_depends if x == a},
        set(),
    ),
    "On which model elements does {} depend directly?": lambda g, a: ({b for x, b in g.depends if x == a}, set()),
    "Which requirements are satisfied by a model element that depends directly on {}?": lambda g, a: (
        g.reqs(g.direct(a)),
        g.direct(a),
    ),
    "Which test cases verify a requirement satisfied by a model element that depends directly on {}?": lambda g, a: (
        g.tests(g.reqs(g.direct(a))),
        g.direct(a) | g.reqs(g.direct(a)),
    ),
    "Which requirements are impacted, directly or indirectly, both if {} changes and if {} changes?": lambda g, a, b: (
        g.impacted(a) & g.impacted(b),
        g.affected(a) | g.affected(b),
    ),
    "Which model elements are affected, directly or indirectly, both if {} changes and if {} changes?": (
        lambda g, a, b: (
            both := g.affected(a) & g.affected(b),
            g.leading_to(g.affected(a) | g.affected(b), both),
        )
    ),
    "Which model element has the largest number of other model elements that depend directly on it?": lambda g: (
        top := {e for e in g.ME if len(g.direct(e)) == max(collections.Counter(b for _, b in g.depends).values())},
        {a for a, b in g.depends if b in top},
    ),
    "How many requirements are impacted, directly or indirectly, if {} changes? List them.": lambda g, a: (
        g.impacted(a),
        g.affected(a),
    ),
    "Which requirements satisfied by {} have no test?": lambda g, a: (g.reqs({a}) & g.untested, set()),
    "Which requirements satisfied by {} are not verified by any test case?": lambda g, a: (
        g.reqs({a}) & g.untested,
        set(),
    ),
    "How many requirements satisfied by {} are verified by exactly one test case? List them.": lambda g, a: (
        g.once(g.reqs({a})),
        g.tests(g.once(g.reqs({a}))),
    ),
    "Which requirements satisfied by {} are verified by more than one test case?": lambda g, a: (
        more := g.reqs({a}) - g.untested - g.once(g.R),
        g.tests(more),
    ),
    "Which model elements that {} depends on directly satisfy at least one requirement that has no "
    "test?": lambda g, a: (
        found := {b for x, b in g.depends if x == a and g.without_test[b]},
        g.reqs(found) & g.untested,
    ),
    "Which requirements are verified by three or more test cases and satisfied by three or more model elements?": (
        lambda g: (
            found := {r for r in g.R if g.count_t[r] > 2 and g.count_me[r] > 2},
            g.tests(found) | g.elements(found),
        )
    ),
    "Which untested requirements are satisfied by three or more model elements?": lambda g: (
        found := {r for r in g.untested if g.count_me[r] > 2},
        g.elements(found),
    ),
    "Which untested requirements are impacted, directly or indirectly, if {} changes?": lambda g, a: (
        g.impacted(a) & g.untested,
        g.affected(a),
    ),
    "How many of the requirements impacted, directly or indirectly, if {} changes are verified by exactly one test "
    "case? List them.": lambda g, a: (
        g.once(g.impacted(a)),
        g.tests(g.once(g.impacted(a))) | g.affected(a),
    ),
    "Which model elements affected, directly or indirectly, if {} changes satisfy at least one requirement that has "
    "no test?": lambda g, a: (
        found := {e for e in g.affected(a) if g.without_test[e]},
        g.leading_to(g.affected(a), found) | g.reqs(found) & g.untested,
    ),
    "Which model elements do not satisfy any requirement?": lambda g: ({e for e in g.ME if not g.count_r[e]}, set()),
    "Which model elements satisfy three or more requirements that have no test?": lambda g: (
        found := {e for e in g.ME if g.without_test[e] > 2},
        g.reqs(found) & g.untested,
    ),
    "Which requirements satisfied by {} are verified by exactly one test case?": lambda g, a: (
        g.once(g.reqs({a})),
        g.tests(g.once(g.reqs({a}))),
    ),
}


def named(text):
    return re.findall(IDENTIFIER, text)


def pattern(text):
    return re.sub(IDENTIFIER, "{}", text)


@pytest.fixture(scope="module", params=list(SIZES))
def name(request):
    return request.param


@pytest.fixture(scope="module")
def links(name):
    return Links(name)


def read(name):
    return yaml.safe_load((ROOT / "eval" / SIZES[name][1]).read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def document(name):
    return read(name)


@pytest.fixture(scope="module")
def questions(document):
    return document["questions"]


def test_the_files_are_what_the_script_writes(capsys):
    assert generator.main(["--check"]) == 0
    assert capsys.readouterr().err == ""


def test_questions_validate_against_the_schema(name, document):
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    questions = schema["properties"]["questions"]
    questions["minItems"] = questions["maxItems"] = len(RULES)
    item = questions["items"]["properties"]
    schema["properties"]["case_study"]["const"] = name
    schema["properties"]["reference_links"]["const"] = f"data/{name}/gold-links.csv"
    item["id"]["pattern"] = f"^{SIZES[name][0]}[0-9]{{2}}$"
    item["author"]["pattern"] = "^AI$"
    item["reviewer"]["pattern"] = "^FL$"
    for field in ("required", "acceptable"):
        item[field]["items"]["pattern"] = f"^{IDENTIFIER}$"
    assert [f"{list(e.path)}: {e.message}" for e in Draft7Validator(schema).iter_errors(document)] == []


def test_identifiers_kinds_and_rules(name, document, questions):
    assert [q["id"] for q in questions] == [f"{SIZES[name][0]}{n:02d}" for n in range(1, len(RULES) + 1)]
    assert collections.Counter(q["kind"] for q in questions) == KINDS
    assert document["rules"] == yaml.safe_load(FROZEN.read_text(encoding="utf-8"))["rules"]


def test_reference_answers_match_the_links(links, questions):
    different = []
    for q in questions:
        subjects = named(q["text"])
        required, acceptable = RULES[pattern(q["text"])](links, *subjects)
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


def test_every_area_is_asked_about(name, questions):
    thread = generator.Thread(ROOT / "data" / name)
    areas = {thread.area(i) for q in questions for i in named(q["text"])}
    assert areas == set(range(SIZES[name][2]))


def test_the_two_sizes_ask_the_same_patterns_on_other_artifacts():
    large, small = (read(name)["questions"] for name in SIZES)
    assert [(q["kind"], pattern(q["text"])) for q in large] == [(q["kind"], pattern(q["text"])) for q in small]
    assert [pattern(q["text"]) for q in large] == list(RULES)
    subjects = [i for q in large + small for i in named(q["text"])]
    assert len(subjects) == len(set(subjects))


def test_the_reviewed_questions_do_not_change():
    """Frozen after the review of 2026-12-22; line ends are read as LF, as on every machine."""
    for file, expected in REVIEWED_SHA256.items():
        content = (ROOT / "eval" / file).read_bytes().replace(b"\r\n", b"\n")
        assert hashlib.sha256(content).hexdigest() == expected
