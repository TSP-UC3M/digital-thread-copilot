"""Write the reference questions of the large threads of version 3 (plan step V3-4, data of scripts/generate_plant.py).

    python scripts/generate_plant_questions.py            write the two question files
    python scripts/generate_plant_questions.py --check    fail when a file differs from what the script writes

The same 40 patterns are asked on data/plant-1008 (L01 to L40) and data/plant-240 (M01 to M40), so that the two
sizes are compared question by question. 8 patterns filter the whole thread. The 32 others name one or two
artifacts, drawn from a fixed seed: the areas are visited in turn, no artifact is named twice, and the subject on
plant-240 is drawn among those whose answer is closest in size to that of the same pattern on plant-1008.
Reference answers come from gold-links.csv with the rules of eval/questions.yaml. In these threads no requirement
depends on another one, so the impact goes through the model elements only.
"""

import argparse
import collections
import csv
import itertools
import json
import random
import sys
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEED = 20261222
FILES = {"plant-1008": ("L", "questions-v3-plant.yaml"), "plant-240": ("M", "questions-v3-plant-240.yaml")}
WHOLE_PLANT = "PLANT-ME000"
AREA_SIZE = {"ME": 26, "R": 48}
"""Model elements and requirements of an area, in the order of their identifiers."""
LONGEST = 15
REVIEWER = "FL"

Answer = tuple[set[str], set[str]]


def closure(links: dict[str, set[str]], start: str) -> set[str]:
    """Everything reached from start through the links, start excluded (the links have no cycle)."""
    seen: set[str] = set()
    todo = [start]
    while todo:
        new = links.get(todo.pop(), set()) - seen
        seen |= new
        todo += new
    return seen


class Thread:
    """The reference links of a generated thread."""

    def __init__(self, folder: Path) -> None:
        links: dict[str, dict[str, set[str]]] = collections.defaultdict(lambda: collections.defaultdict(set))
        inverse: dict[str, dict[str, set[str]]] = collections.defaultdict(lambda: collections.defaultdict(set))
        with (folder / "gold-links.csv").open(encoding="utf-8", newline="") as file:
            for row in csv.DictReader(file):
                links[row["relation"]][row["source_id"]].add(row["target_id"])
                inverse[row["relation"]][row["target_id"]].add(row["source_id"])
        self.sat, self.sat_by = dict(links["satisfies"]), dict(inverse["satisfies"])
        self.ver, self.ver_by = dict(links["verifies"]), dict(inverse["verifies"])
        self.needs, self.needed_by = dict(links["depends-on"]), dict(inverse["depends-on"])
        self.reqs = sorted(self.sat_by)
        self.elements = sorted({WHOLE_PLANT, *self.sat, *self.needs, *self.needed_by})
        self.cases = sorted(self.ver)

    def up(self, element: str) -> set[str]:
        return closure(self.needed_by, element)

    def requirements(self, elements: set[str]) -> set[str]:
        return {r for e in elements for r in self.sat.get(e, ())}

    def tests(self, requirements: set[str]) -> set[str]:
        return {t for r in requirements for t in self.ver_by.get(r, ())}

    def by_tests(self, requirements: set[str], low: int, high: int = 1000) -> set[str]:
        return {r for r in requirements if low <= len(self.ver_by.get(r, ())) <= high}

    def impacted(self, element: str) -> set[str]:
        return self.requirements({element} | self.up(element))

    def untested(self, element: str) -> set[str]:
        return self.by_tests(self.sat.get(element, set()), 0, 0)

    def area(self, artifact: str) -> int:
        """Rank of the area of a model element, a requirement or a test case (that of its first requirement)."""
        if artifact.startswith("PLANT-T"):
            artifact = min(self.ver[artifact])
        letters = "ME" if artifact.startswith("PLANT-ME") else "R"
        return (int(artifact.removeprefix("PLANT-" + letters)) - 1) // AREA_SIZE[letters]


def shared(t: Thread, a: str, b: str) -> set[str]:
    return t.sat.get(a, set()) & t.sat.get(b, set())


def path(t: Thread, starts: tuple[str, ...], required: set[str]) -> set[str]:
    """Affected elements through which a required one is reached."""
    return {e for s in starts for e in t.up(s) if t.up(e) & required}


def with_tests(t: Thread, required: set[str], more: set[str] | None = None) -> Answer:
    return required, t.tests(required) | (more or set())


def largest_direct(t: Thread) -> Answer:
    size = max(map(len, t.needed_by.values()))
    required = {e for e, dependents in t.needed_by.items() if len(dependents) == size}
    return required, {d for e in required for d in t.needed_by[e]}


def exactly_one(t: Thread) -> Answer:
    required = {e for e in t.elements if len(t.sat.get(e, ())) == 1}
    return required, t.requirements(required)


def five_or_more(t: Thread) -> Answer:
    required = {e for e in t.elements if len(t.sat.get(e, ())) >= 5}
    return required, t.requirements(required)


def many_tests_many_elements(t: Thread) -> Answer:
    required = {r for r in t.by_tests(set(t.reqs), 3) if len(t.sat_by[r]) >= 3}
    return with_tests(t, required, {e for r in required for e in t.sat_by[r]})


def untested_many_elements(t: Thread) -> Answer:
    required = {r for r in t.by_tests(set(t.reqs), 0, 0) if len(t.sat_by[r]) >= 3}
    return required, {e for r in required for e in t.sat_by[r]}


def three_untested(t: Thread) -> Answer:
    required = {e for e in t.elements if len(t.untested(e)) >= 3}
    return required, {r for e in required for r in t.untested(e)}


def needed_with_untested(t: Thread, a: str) -> Answer:
    required = {e for e in t.needs.get(a, ()) if t.untested(e)}
    return required, {r for e in required for r in t.untested(e)}


def affected_with_untested(t: Thread, a: str) -> Answer:
    required = {e for e in t.up(a) if t.untested(e)}
    return required, path(t, (a,), required) | {r for e in required for r in t.untested(e)}


def two_changes(t: Thread, a: str, b: str) -> Answer:
    required = t.up(a) & t.up(b)
    return required, path(t, (a, b), required)


# Conditions on the artifacts drawn: the question must need the step it is written for.


def indirect(t: Thread, a: str) -> bool:
    """Some elements are affected through another one."""
    return t.up(a) > t.needed_by.get(a, set())


def deep(t: Thread, a: str) -> bool:
    return closure(t.needs, a) > t.needs.get(a, set())


def some_left_out(t: Thread, a: str) -> bool:
    """Some requirements of the element have a test and some have none."""
    return 0 < len(t.untested(a)) < len(t.sat.get(a, ()))


def two_requirements(t: Thread, a: str) -> bool:
    return len(t.ver[a]) == 2


def fewer_than(whole: Callable[[Thread, str], set[str]], answer: Callable[..., Answer]) -> Callable[..., bool]:
    """The answer leaves out a part of the first list, so that the filter of the question matters."""
    return lambda t, a: len(answer(t, a)[0]) < len(whole(t, a))


def once(t: Thread, a: str) -> Answer:
    return with_tests(t, t.by_tests(t.sat.get(a, set()), 1, 1))


def several(t: Thread, a: str) -> Answer:
    return with_tests(t, t.by_tests(t.sat.get(a, set()), 2))


def own(t: Thread, a: str) -> set[str]:
    return t.sat.get(a, set())


def separate(t: Thread, a: str, b: str) -> bool:
    """Neither element depends on the other, and each change has effects of its own."""
    return bool(b not in t.up(a) and a not in t.up(b) and t.up(a) - t.up(b) and t.up(b) - t.up(a))


@dataclass(frozen=True)
class Pattern:
    kind: str
    text: str
    subject: str
    """What is drawn: "ME", "R", "T", "ME ME" (two elements of an area) or "" (question on the whole thread)."""
    answer: Callable[..., Answer]
    smallest: int = 2
    condition: Callable[..., bool] = lambda *_: True


TRACE, IMPACT, COVER = "traceability", "impact", "coverage"
PATTERNS = [
    Pattern(TRACE, "Which test cases verify requirement {0}?",
            "R", lambda t, a: (t.ver_by.get(a, set()), set())),
    Pattern(TRACE, "Which model elements satisfy {0}?", "R", lambda t, a: (t.sat_by[a], set())),
    Pattern(TRACE, "Which requirements does {0} satisfy?", "ME", lambda t, a: (t.sat.get(a, set()), set()), 3),
    Pattern(TRACE, "Which requirements does {0} verify?", "T", lambda t, a: (t.ver[a], set())),
    Pattern(TRACE, "Which requirements are satisfied by both {0} and {1}?",
            "ME ME", lambda t, a, b: (shared(t, a, b), set())),
    Pattern(TRACE, "Which model elements satisfy a requirement verified by {0}?", "T",
            lambda t, a: ({e for r in t.ver[a] for e in t.sat_by[r]}, t.ver[a]), 3, two_requirements),
    Pattern(TRACE, "Which test cases verify a requirement satisfied by {0}?", "ME",
            lambda t, a: (t.tests(t.sat.get(a, set())), t.sat.get(a, set())), 3),
    Pattern(TRACE, "Which model elements satisfy exactly one requirement?", "", exactly_one),
    Pattern(TRACE, "Which requirements are verified by four or more test cases?", "",
            lambda t: with_tests(t, t.by_tests(set(t.reqs), 4))),
    Pattern(TRACE, "Which model elements satisfy five or more requirements?", "", five_or_more),
    Pattern(TRACE, "Which other model elements satisfy at least one of the requirements that {0} satisfies?",
            "ME",
            lambda t, a: ({e for r in t.sat.get(a, ()) for e in t.sat_by[r]} - {a}, t.sat.get(a, set()))),
    Pattern(TRACE, "How many requirements does {0} satisfy? List them.",
            "ME", lambda t, a: (t.sat.get(a, set()), set()), 3),
    Pattern(TRACE, "Which test cases verify a requirement satisfied by both {0} and {1}?", "ME ME",
            lambda t, a, b: (t.tests(shared(t, a, b)), shared(t, a, b))),
    Pattern(IMPACT, "Which model elements are affected, directly or indirectly, if {0} changes?", "ME",
            lambda t, a: (t.up(a), set()), 3, indirect),
    Pattern(IMPACT, "Which model elements depend, directly or indirectly, on {0}?", "ME",
            lambda t, a: (t.up(a), set()), 3, indirect),
    Pattern(IMPACT, "Which model elements depend directly on {0}?", "ME",
            lambda t, a: (t.needed_by.get(a, set()), set()), 3, indirect),
    Pattern(IMPACT, "Which requirements are impacted, directly or indirectly, if {0} changes?", "ME",
            lambda t, a: (t.impacted(a), t.up(a)), 5, indirect),
    Pattern(IMPACT, "Which test cases must be re-run, directly or indirectly, if {0} changes?", "ME",
            lambda t, a: (t.tests(t.impacted(a)), t.up(a) | t.impacted(a)), 5, indirect),
    Pattern(IMPACT, "How many test cases must be re-run, directly or indirectly, if {0} changes? List them.",
            "ME",
            lambda t, a: (t.tests(t.impacted(a)), t.up(a) | t.impacted(a)), 5, indirect),
    Pattern(IMPACT, "On which model elements does {0} depend, directly or indirectly?", "ME",
            lambda t, a: (closure(t.needs, a), set()), 3, deep),
    Pattern(IMPACT, "On which model elements does {0} depend directly?",
            "ME", lambda t, a: (t.needs.get(a, set()), set()), 2, deep),
    Pattern(IMPACT, "Which requirements are satisfied by a model element that depends directly on {0}?", "ME",
            lambda t, a: (t.requirements(t.needed_by.get(a, set())), t.needed_by.get(a, set())), 3, indirect),
    Pattern(IMPACT, "Which test cases verify a requirement satisfied by a model element that depends directly on {0}?",
            "ME",
            lambda t, a: (t.tests(t.requirements(t.needed_by.get(a, set()))),
                          t.needed_by.get(a, set()) | t.requirements(t.needed_by.get(a, set()))), 3, indirect),
    Pattern(IMPACT, "Which requirements are impacted, directly or indirectly, both if {0} changes and if {1} changes?",
            "ME ME",
            lambda t, a, b: (t.impacted(a) & t.impacted(b), t.up(a) | t.up(b)), 2, separate),
    Pattern(IMPACT, "Which model elements are affected, directly or indirectly, both if {0} changes and if {1} "
            "changes?", "ME ME",
            two_changes, 2, separate),
    Pattern(IMPACT, "Which model element has the largest number of other model elements that depend directly on it?",
            "",
            largest_direct),
    Pattern(IMPACT, "How many requirements are impacted, directly or indirectly, if {0} changes? List them.",
            "ME",
            lambda t, a: (t.impacted(a), t.up(a)), 5, indirect),
    Pattern(COVER, "Which requirements satisfied by {0} have no test?",
            "ME", lambda t, a: (t.untested(a), set()), 2, some_left_out),
    Pattern(COVER, "Which requirements satisfied by {0} are not verified by any test case?", "ME",
            lambda t, a: (t.untested(a), set()), 1, some_left_out),
    Pattern(COVER, "How many requirements satisfied by {0} are verified by exactly one test case? List them.",
            "ME",
            once, 2, some_left_out),
    Pattern(COVER, "Which requirements satisfied by {0} are verified by more than one test case?", "ME",
            several, 2, fewer_than(own, several)),
    Pattern(COVER, "Which model elements that {0} depends on directly satisfy at least one requirement that "
            "has no test?", "ME",
            needed_with_untested, 2, fewer_than(lambda t, a: t.needs.get(a, set()), needed_with_untested)),
    Pattern(COVER, "Which requirements are verified by three or more test cases and satisfied by three or "
            "more model elements?", "", many_tests_many_elements),
    Pattern(COVER, "Which untested requirements are satisfied by three or more model elements?",
            "", untested_many_elements),
    Pattern(COVER, "Which untested requirements are impacted, directly or indirectly, if {0} changes?", "ME",
            lambda t, a: (t.by_tests(t.impacted(a), 0, 0), t.up(a)), 2, indirect),
    Pattern(COVER, "How many of the requirements impacted, directly or indirectly, if {0} changes are verified by "
            "exactly one test case? List them.", "ME",
            lambda t, a: with_tests(t, t.by_tests(t.impacted(a), 1, 1), t.up(a)), 3, indirect),
    Pattern(COVER, "Which model elements affected, directly or indirectly, if {0} changes satisfy at least one "
            "requirement that has no test?", "ME", affected_with_untested, 2,
            lambda t, a: indirect(t, a) and fewer_than(Thread.up, affected_with_untested)(t, a)),
    Pattern(COVER, "Which model elements do not satisfy any requirement?", "",
            lambda t: ({e for e in t.elements if not t.sat.get(e)}, set())),
    Pattern(COVER, "Which model elements satisfy three or more requirements that have no test?",
            "", three_untested),
    Pattern(COVER, "Which requirements satisfied by {0} are verified by exactly one test case?", "ME",
            once, 2, fewer_than(own, once)),
]  # fmt: skip


def candidates(t: Thread, pattern: Pattern, area: int, used: set[str]) -> list[tuple[str, ...]]:
    """Subjects of an area that fit the pattern, none of them named by an earlier question."""
    if pattern.subject == "R":
        pool = t.reqs
    elif pattern.subject == "T":
        pool = t.cases
    else:
        pool = [e for e in t.elements if e != WHOLE_PLANT]
    pool = [a for a in pool if t.area(a) == area and a not in used]
    return [
        chosen
        for chosen in itertools.combinations(pool, len(pattern.subject.split()))
        if pattern.condition(t, *chosen) and pattern.smallest <= len(pattern.answer(t, *chosen)[0]) <= LONGEST
    ]


def draw(threads: dict[str, Thread]) -> dict[str, list[tuple[str, ...]]]:
    """The subjects of every question of the two files, in the order of the patterns."""
    rng = random.Random(SEED)
    used: set[str] = set()
    turns = {}
    for name, thread in threads.items():
        areas = list(range(1 + max(thread.area(r) for r in thread.reqs)))
        rng.shuffle(areas)
        turns[name] = areas
    chosen: dict[str, list[tuple[str, ...]]] = {name: [] for name in threads}
    for pattern in PATTERNS:
        size = None
        for name, thread in threads.items():
            if not pattern.subject:
                chosen[name].append(())
                continue
            options = {area: candidates(thread, pattern, area, used) for area in turns[name]}
            sizes = {o: len(pattern.answer(thread, *o)[0]) for found in options.values() for o in found}
            # The first file takes any size, the second one the size closest to it.
            gap = min(abs(s - size) for s in sizes.values()) if size is not None else None
            fitting = {
                a: [o for o in found if gap is None or abs(sizes[o] - size) == gap] for a, found in options.items()
            }
            # The next area in turn that holds a fitting subject goes to the end of the turn.
            area = next(a for a in turns[name] if fitting[a])
            turns[name].remove(area)
            turns[name].append(area)
            subject = rng.choice(fitting[area])
            size = sizes[subject]
            used |= set(subject)
            chosen[name].append(subject)
    return chosen


def questions_yaml(thread: Thread, name: str, subjects: list[tuple[str, ...]]) -> str:
    letter, _ = FILES[name]
    frozen = (ROOT / "eval" / "questions.yaml").read_text(encoding="utf-8")
    rules = frozen[frozen.index("rules:") : frozen.index("questions:\n")]
    lines = [
        f"# Reference questions of version 3 on data/{name} (plan step V3-4).",
        "# Generated by scripts/generate_plant_questions.py: do not edit, change the script. The 40 patterns were",
        "# written by an AI assistant without reading the code of the agent, the descriptions of its tools or any run",
        "# file, and before any run on this thread; the subjects are drawn by the script from a fixed seed.",
        "# Question n has the same pattern in questions-v3-plant.yaml (L) and questions-v3-plant-240.yaml (M).",
        "# Reviewed by Ferdinand Lacroix on 2026-12-22. Frozen by the SHA-256 written in",
        "# tests/unit/test_eval_questions_v3_plant.py.",
        "schema_version: 1",
        f'case_study: "{name}"',
        f'reference_links: "data/{name}/gold-links.csv"',
        rules + "questions:",
    ]
    for number, (pattern, subject) in enumerate(zip(PATTERNS, subjects, strict=True), 1):
        required, acceptable = pattern.answer(thread, *subject)
        lines += [
            f'  - id: "{letter}{number:02d}"',
            f'    kind: "{pattern.kind}"',
            f'    text: "{pattern.text.format(*subject)}"',
            f"    required: {json.dumps(sorted(required))}",
            f"    acceptable: {json.dumps(sorted(acceptable - required - set(subject)))}",
            '    author: "AI"',
            f'    reviewer: "{REVIEWER}"',
        ]
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="write nothing; fail when a file differs")
    check = parser.parse_args(argv).check
    threads = {name: Thread(ROOT / "data" / name) for name in FILES}
    subjects = draw(threads)
    different = []
    for name, (_, file) in FILES.items():
        content = questions_yaml(threads[name], name, subjects[name])
        target = ROOT / "eval" / file
        if not check:
            target.write_text(content, encoding="utf-8", newline="\n")
        elif not target.exists() or target.read_text(encoding="utf-8") != content:
            different.append(file)
    if different:
        print("different from the script: " + ", ".join(different), file=sys.stderr)
    return 1 if different else 0


if __name__ == "__main__":
    raise SystemExit(main())
