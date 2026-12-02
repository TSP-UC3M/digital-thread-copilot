"""Impact tool (FR-TOOL-03): the artifacts affected, directly or not, when a model element or a requirement changes.

Rules of the reference questions (`eval/questions.yaml`, frozen by the tag eval-questions-v1), applied to the
satisfies, verifies and depends-on links of the graph:

1. A depends-on B: A is affected when B changes, transitively.
2. A changed model element affects the requirements satisfied by itself and by the elements that depend on it,
   then the requirements that depend on those.
3. Affected requirements affect the test cases that verify them.
4. A changed requirement affects the elements that satisfy it and those that satisfy the requirements that
   depend on it.

The changed artifact is returned apart, never in the affected lists.
"""

from digital_thread_copilot.core.graph import GraphRepository
from digital_thread_copilot.core.tools.artifacts import IDENTIFIER, find, ids_of

NAME = "impact"
DESCRIPTION = (
    "Return the model elements, requirements and test cases affected, directly or indirectly, when a model "
    "element or a requirement changes (transitive depends-on, then satisfies, then verifies)."
)
INPUT_SCHEMA = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "title": "impact input",
    "type": "object",
    "properties": {
        "id": {**IDENTIFIER, "description": "Identifier of the changed model element or requirement"},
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
    "required": ["changed", "model_elements", "requirements", "test_cases"],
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


def run(repository: GraphRepository, id: str) -> dict:
    changed = find(repository, id, ("model_element", "requirement"))
    bindings = {"x": changed.node}
    elements, requirements, tests = (ids_of(repository, sparql, bindings) for sparql in _QUERIES[changed.kind])
    return {
        "changed": {"id": changed.id, "kind": changed.kind},
        "model_elements": [element for element in elements if element != changed.id],
        "requirements": [requirement for requirement in requirements if requirement != changed.id],
        "test_cases": tests,
    }
