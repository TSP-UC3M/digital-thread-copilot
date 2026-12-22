"""Trace tool (FR-TOOL-02): every artifact directly linked to a given artifact, in both directions."""

from digital_thread_copilot.core.graph import DTC, GraphRepository
from digital_thread_copilot.core.tools.artifacts import IDENTIFIER, KIND, ToolError, find, identifiers

NAME = "trace"
DESCRIPTION = (
    "Return an artifact (requirement, model element, test case or test result) with its text, and every "
    "artifact directly linked to it: satisfies, verifies, depends-on and reports-on, outgoing and incoming. "
    "One call traces one artifact: for a question about several artifacts, call it once per artifact. For "
    "example, to compare how many test cases verify each requirement, call it once per requirement, count the "
    "incoming verifies links of each answer, then compare the counts."
)
RELATIONS = {
    DTC.satisfies: "satisfies",
    DTC.verifies: "verifies",
    DTC.dependsOn: "depends-on",
    DTC.reportsOn: "reports-on",
}
INPUT_SCHEMA = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "title": "trace input",
    "type": "object",
    "properties": {"id": {**IDENTIFIER, "description": "Identifier of the artifact, for example GPCA-R01"}},
    "required": ["id"],
    "additionalProperties": False,
}
_SUMMARY = {
    "type": "object",
    "properties": {"id": IDENTIFIER, "kind": KIND, "title": {"type": "string"}, "text": {"type": "string"}},
    "required": ["id", "kind", "title", "text"],
    "additionalProperties": False,
}
OUTPUT_SCHEMA = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "title": "trace output",
    "type": "object",
    "properties": {
        "artifact": _SUMMARY,
        "links": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "relation": {"enum": sorted(RELATIONS.values())},
                    "direction": {"enum": ["incoming", "outgoing"]},
                    "id": IDENTIFIER,
                    "kind": KIND,
                    "title": {"type": "string"},
                },
                "required": ["relation", "direction", "id", "kind", "title"],
                "additionalProperties": False,
            },
        },
    },
    "required": ["artifact", "links"],
    "additionalProperties": False,
}
_OUTGOING = "SELECT ?p ?other WHERE { ?node ?p ?other }"
_INCOMING = "SELECT ?p ?other WHERE { ?other ?p ?node }"


def run(repository: GraphRepository, id: str) -> dict:
    artifact = find(repository, id)
    names = identifiers(repository)
    links = []
    for direction, sparql in (("outgoing", _OUTGOING), ("incoming", _INCOMING)):
        for predicate, other in repository.select(sparql, {"node": artifact.node}):
            if predicate not in RELATIONS or other not in names:
                continue
            try:
                linked = find(repository, names[other])
            except ToolError:  # linked node of another kind: not an artifact of the tools
                continue
            links.append(
                {
                    "relation": RELATIONS[predicate],
                    "direction": direction,
                    "id": linked.id,
                    "kind": linked.kind,
                    "title": linked.title,
                }
            )
    links.sort(key=lambda link: (link["relation"], link["direction"], link["id"]))
    return {"artifact": artifact.summary(), "links": links}
