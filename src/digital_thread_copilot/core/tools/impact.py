"""Impact tool (FR-TOOL-03): the artifacts affected, directly or not, when a model element or a requirement changes.

Rules of the reference questions (`eval/questions.yaml`, frozen by the tag eval-questions-v1), applied to the
satisfies, verifies and depends-on links of the graph:

1. A depends-on B: A is affected when B changes, transitively.
2. A changed model element affects the requirements satisfied by itself and by the elements that depend on it,
   then the requirements that depend on those.
3. Affected requirements affect the test cases that verify them.
4. A changed requirement affects the elements that satisfy it and those that satisfy the requirements that
   depend on it.

The changed artifact is returned apart, never in the affected lists. Version 2 (plan step X1): the optional
input `kinds` returns only the affected lists of the kinds a question names, so that an answer about the
affected model elements does not cite the requirements and test cases as well; without it, the three lists are
returned as in v1.0.0.
"""

from digital_thread_copilot.core.graph import GraphRepository
from digital_thread_copilot.core.tools.artifacts import IDENTIFIER, find, ids_of

NAME = "impact"
DESCRIPTION = (
    "Return the model elements, requirements and test cases affected, directly or indirectly, when a model "
    "element or a requirement changes (transitive depends-on, then satisfies, then verifies). One call takes "
    "one changed element: when several model elements or requirements change, call it once per changed "
    "element, then combine the answers, keeping which change affects which artifact. Ask only for the kinds of "
    'artifact the question names with kinds, for example kinds ["model_element"] when the question asks which '
    "model elements are affected; without kinds, all three lists are returned."
)
AFFECTED = {"model_element": "model_elements", "requirement": "requirements", "test_case": "test_cases"}
"""Kind of artifact named in `kinds` -> list of the output that holds the affected artifacts of that kind."""
INPUT_SCHEMA = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "title": "impact input",
    "type": "object",
    "properties": {
        "id": {**IDENTIFIER, "description": "Identifier of the changed model element or requirement"},
        "kinds": {
            "type": "array",
            "items": {"enum": list(AFFECTED)},
            "minItems": 1,
            "uniqueItems": True,
            "description": "Kinds of affected artifact to return; absent: all three",
        },
    },
    "required": ["id"],
    "additionalProperties": False,
}
_IDS = {"type": "array", "items": IDENTIFIER, "uniqueItems": True}
OUTPUT_SCHEMA = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "title": "impact output",
    "type": "object",
    "properties": {
        "changed": {
            "type": "object",
            "properties": {"id": IDENTIFIER, "kind": {"enum": ["model_element", "requirement"]}},
            "required": ["id", "kind"],
            "additionalProperties": False,
        },
        "model_elements": _IDS,
        "requirements": _IDS,
        "test_cases": _IDS,
    },
    "required": ["changed"],
    "additionalProperties": False,
}
# A changed model element ?x (rules 1, 2, 3).
_ELEMENT_ELEMENTS = "SELECT ?e WHERE { ?e dtc:dependsOn+ ?x ; a dtc:PartDefinition }"
_ELEMENT_REQUIREMENTS = """SELECT ?r WHERE {
    ?e dtc:dependsOn* ?x . ?e dtc:satisfies ?s . ?r dtc:dependsOn* ?s . ?r a dtc:Requirement }"""
_ELEMENT_TESTS = """SELECT ?t WHERE {
    ?e dtc:dependsOn* ?x . ?e dtc:satisfies ?s . ?r dtc:dependsOn* ?s . ?t dtc:verifies ?r ; a dtc:TestCase }"""
# A changed requirement ?x (rules 1, 3, 4).
_REQUIREMENT_ELEMENTS = "SELECT ?e WHERE { ?r dtc:dependsOn* ?x . ?e dtc:satisfies ?r ; a dtc:PartDefinition }"
_REQUIREMENT_REQUIREMENTS = "SELECT ?r WHERE { ?r dtc:dependsOn+ ?x ; a dtc:Requirement }"
_REQUIREMENT_TESTS = "SELECT ?t WHERE { ?r dtc:dependsOn* ?x . ?t dtc:verifies ?r ; a dtc:TestCase }"
_QUERIES = {
    "model_element": (_ELEMENT_ELEMENTS, _ELEMENT_REQUIREMENTS, _ELEMENT_TESTS),
    "requirement": (_REQUIREMENT_ELEMENTS, _REQUIREMENT_REQUIREMENTS, _REQUIREMENT_TESTS),
}


def run(repository: GraphRepository, id: str, kinds: list[str] | None = None) -> dict:
    changed = find(repository, id, ("model_element", "requirement"))
    bindings = {"x": changed.node}
    wanted = set(AFFECTED) if kinds is None else set(kinds)
    result: dict = {"changed": {"id": changed.id, "kind": changed.kind}}
    for kind, sparql in zip(AFFECTED, _QUERIES[changed.kind], strict=True):
        if kind in wanted:
            result[AFFECTED[kind]] = [found for found in ids_of(repository, sparql, bindings) if found != changed.id]
    return result
