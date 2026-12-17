"""Coverage gaps tool (FR-TOOL-05): the requirements that no test case verifies."""

from digital_thread_copilot.core.graph import GraphRepository
from digital_thread_copilot.core.tools.artifacts import IDENTIFIER, find, ids_of

NAME = "coverage_gaps"
DESCRIPTION = (
    "Return each requirement that no test case verifies; with satisfied_by, only the requirements satisfied by "
    "that model element. Without satisfied_by, one call answers for all requirements. To compare model "
    "elements, call it once per model element with satisfied_by. It lists only the requirements with no test "
    "case: to count the test cases of each requirement, call coverage_matrix once."
)
INPUT_SCHEMA = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "title": "coverage_gaps input",
    "type": "object",
    "properties": {
        "satisfied_by": {
            "anyOf": [IDENTIFIER, {"type": "null"}],
            "description": "Optional, identifier of a model element (GPCA-ME03); null or absent: all requirements",
        },
    },
    "additionalProperties": False,
}
OUTPUT_SCHEMA = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "title": "coverage_gaps output",
    "type": "object",
    "properties": {
        "satisfied_by": {"anyOf": [IDENTIFIER, {"type": "null"}]},
        "requirements": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {"id": IDENTIFIER, "title": {"type": "string"}},
                "required": ["id", "title"],
                "additionalProperties": False,
            },
        },
    },
    "required": ["satisfied_by", "requirements"],
    "additionalProperties": False,
}
_GAPS = "SELECT ?r WHERE { ?r a dtc:Requirement . FILTER NOT EXISTS { ?t dtc:verifies ?r } }"
_GAPS_OF_ELEMENT = (
    "SELECT ?r WHERE { ?x dtc:satisfies ?r . ?r a dtc:Requirement . FILTER NOT EXISTS { ?t dtc:verifies ?r } }"
)


def run(repository: GraphRepository, satisfied_by: str | None = None) -> dict:
    if satisfied_by is None:
        gaps = ids_of(repository, _GAPS, {})
    else:
        element = find(repository, satisfied_by, ("model_element",))
        gaps = ids_of(repository, _GAPS_OF_ELEMENT, {"x": element.node})
    return {
        "satisfied_by": satisfied_by,
        "requirements": [{"id": gap, "title": find(repository, gap).title} for gap in gaps],
    }
