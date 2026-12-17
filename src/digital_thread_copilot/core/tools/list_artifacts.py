"""List artifacts tool (plan step X2 of version 2): the requirements, model elements or test cases of the graph.

One call lists every artifact of one kind with its identifier and title, optionally narrowed by filters read
from the links of the graph: with or without a test case (requirements), satisfied by a model element
(requirements), satisfying a requirement (model elements), verifying a requirement (test cases), depending
directly on a given artifact (any kind). Filters combine with "and". The count comes with the list, so that a
listing or counting question ("which requirements have no test", "how many requirements does ME03 satisfy")
needs one call. Nothing is run and nothing is inferred: only the links stored in the graph are read.

The graph has no priority of requirements (the requirement file has none), so there is no priority filter.
Not in `TOOLS`: registering it changes the replay fingerprints (plan of version 2, round 2, step X7).
"""

from digital_thread_copilot.core.graph import GraphRepository
from digital_thread_copilot.core.tools.artifacts import IDENTIFIER, ToolError, find, ids_of

NAME = "list_artifacts"
DESCRIPTION = (
    "List every artifact of one kind (requirement, model_element or test_case) with its identifier and title, "
    "and their count, optionally filtered: has_test (requirements with or without a test case), satisfied_by "
    "(requirements satisfied by a model element), satisfies (model elements satisfying a requirement), "
    "verifies (test cases verifying a requirement), depends_on (artifacts with a direct depends-on link to "
    "the given artifact). Filters combine with and. Use it for listing and aggregate questions: which or how "
    "many requirements, model elements or test cases match a condition, in one call."
)
LISTED_KINDS = ["model_element", "requirement", "test_case"]
FILTERS = {
    # filter name: (kinds it applies to, kinds of the artifact it names, SPARQL test on ?a and ?x)
    "satisfied_by": (("requirement",), ("model_element",), "?x dtc:satisfies ?a ."),
    "satisfies": (("model_element",), ("requirement",), "?a dtc:satisfies ?x ."),
    "verifies": (("test_case",), ("requirement",), "?a dtc:verifies ?x ."),
    "depends_on": (tuple(LISTED_KINDS), tuple(LISTED_KINDS), "?a dtc:dependsOn ?x ."),
}
_CLASSES = {"requirement": "dtc:Requirement", "model_element": "dtc:PartDefinition", "test_case": "dtc:TestCase"}
_HAS_TEST = "FILTER EXISTS { ?t dtc:verifies ?a }"
_NO_TEST = "FILTER NOT EXISTS { ?t dtc:verifies ?a }"
_OPTIONAL_ID = {"anyOf": [IDENTIFIER, {"type": "null"}]}
INPUT_SCHEMA = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "title": "list_artifacts input",
    "type": "object",
    "properties": {
        "kind": {"enum": LISTED_KINDS, "description": "Kind of the artifacts to list"},
        "has_test": {
            "anyOf": [{"type": "boolean"}, {"type": "null"}],
            "description": "Requirements only. true: verified by at least one test case; false: by none",
        },
        "satisfied_by": {
            **_OPTIONAL_ID,
            "description": "Requirements only. Identifier of a model element (GPCA-ME03)",
        },
        "satisfies": {**_OPTIONAL_ID, "description": "Model elements only. Identifier of a requirement (GPCA-R01)"},
        "verifies": {**_OPTIONAL_ID, "description": "Test cases only. Identifier of a requirement (GPCA-R01)"},
        "depends_on": {
            **_OPTIONAL_ID,
            "description": "Identifier of an artifact; keeps the artifacts with a direct depends-on link to it",
        },
    },
    "required": ["kind"],
    "additionalProperties": False,
}
OUTPUT_SCHEMA = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "title": "list_artifacts output",
    "type": "object",
    "properties": {
        "kind": {"enum": LISTED_KINDS},
        "filters": {
            "type": "object",
            "properties": {
                "has_test": {"type": "boolean"},
                **{name: IDENTIFIER for name in FILTERS},
            },
            "additionalProperties": False,
        },
        "count": {"type": "integer", "minimum": 0},
        "artifacts": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {"id": IDENTIFIER, "title": {"type": "string"}},
                "required": ["id", "title"],
                "additionalProperties": False,
            },
        },
    },
    "required": ["kind", "filters", "count", "artifacts"],
    "additionalProperties": False,
}


def run(
    repository: GraphRepository,
    kind: str,
    has_test: bool | None = None,
    satisfied_by: str | None = None,
    satisfies: str | None = None,
    verifies: str | None = None,
    depends_on: str | None = None,
) -> dict:
    given = {"satisfied_by": satisfied_by, "satisfies": satisfies, "verifies": verifies, "depends_on": depends_on}
    patterns = [f"?a a {_CLASSES[kind]} ."]
    bindings = {}
    filters: dict = {}
    if has_test is not None:
        if kind != "requirement":
            raise ToolError(f"has_test applies to requirements only, not to {kind}")
        patterns.append(_HAS_TEST if has_test else _NO_TEST)
        filters["has_test"] = has_test
    for index, (name, identifier) in enumerate(given.items()):
        if identifier is None:
            continue
        kinds, target_kinds, pattern = FILTERS[name]
        if kind not in kinds:
            raise ToolError(f"{name} applies to {', '.join(kinds)} only, not to {kind}")
        variable = f"x{index}"
        bindings[variable] = find(repository, identifier, target_kinds).node
        patterns.append(pattern.replace("?x", f"?{variable}"))
        filters[name] = identifier
    sparql = "SELECT ?a WHERE { " + " ".join(patterns) + " }"
    found = ids_of(repository, sparql, bindings)
    return {
        "kind": kind,
        "filters": filters,
        "count": len(found),
        "artifacts": [{"id": identifier, "title": find(repository, identifier).title} for identifier in found],
    }
