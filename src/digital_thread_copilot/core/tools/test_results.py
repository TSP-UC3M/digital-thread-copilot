"""Test execution tool (FR-TOOL-04): the results of the test cases linked to an artifact.

No executable model of the pump (fallback of block D, decisions T7 and D4-RES): the tool runs nothing and
returns the recorded result of each test case, as ingested from the JUnit XML file (status passed, failed or
not-run; a test skipped in JUnit XML is not-run with its reason, decision G3-SKIP). The output says so in
`mode`. Linked test cases: the test case itself, the test case of a test result, the test cases that verify a
requirement, and those that verify a requirement that a model element satisfies.
"""

from digital_thread_copilot.core.graph import GraphRepository
from digital_thread_copilot.core.tools.artifacts import IDENTIFIER, KIND, find, identifiers, ids_of

NAME = "test_results"
DESCRIPTION = (
    "Return the result of each test case linked to an artifact (the test case itself, or the test cases that "
    "verify a requirement or the requirements of a model element). Results are the recorded ones: no test is "
    "executed in this version."
)
STATUSES = ["failed", "no-result", "not-run", "passed"]
INPUT_SCHEMA = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "title": "test_results input",
    "type": "object",
    "properties": {"id": {**IDENTIFIER, "description": "Identifier of a test case, requirement or model element"}},
    "required": ["id"],
    "additionalProperties": False,
}
OUTPUT_SCHEMA = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "title": "test_results output",
    "type": "object",
    "properties": {
        "artifact": {
            "type": "object",
            "properties": {"id": IDENTIFIER, "kind": KIND},
            "required": ["id", "kind"],
            "additionalProperties": False,
        },
        "mode": {"const": "recorded", "description": "Results as recorded in the JUnit XML file; nothing is run"},
        "results": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "test_case": IDENTIFIER,
                    "title": {"type": "string"},
                    "verifies": {"type": "array", "items": IDENTIFIER},
                    "result": {"anyOf": [IDENTIFIER, {"type": "null"}]},
                    "status": {"enum": STATUSES},
                    "reason": {"type": "string"},
                },
                "required": ["test_case", "title", "verifies", "result", "status", "reason"],
                "additionalProperties": False,
            },
        },
    },
    "required": ["artifact", "mode", "results"],
    "additionalProperties": False,
}
_LINKED = {
    "test_result": "SELECT ?t WHERE { ?x dtc:reportsOn ?t }",
    "requirement": "SELECT ?t WHERE { ?t dtc:verifies ?x }",
    "model_element": "SELECT ?t WHERE { ?x dtc:satisfies ?r . ?t dtc:verifies ?r }",
}
_VERIFIES = "SELECT ?r WHERE { ?t dtc:verifies ?r }"
_RESULT = """
SELECT ?result ?status ?reason WHERE {
    ?result dtc:reportsOn ?t ; oslc_qm:status ?status .
    OPTIONAL { ?result dcterms:description ?reason }
}"""


def run(repository: GraphRepository, id: str) -> dict:
    artifact = find(repository, id)
    names = identifiers(repository)
    results = []
    if artifact.kind == "test_case":
        linked = [artifact.id]
    else:
        linked = ids_of(repository, _LINKED[artifact.kind], {"x": artifact.node})
    for test_case_id in linked:
        test_case = find(repository, test_case_id, ("test_case",))
        rows = repository.query(_RESULT, {"t": test_case.node})
        rows = sorted(rows, key=lambda row: (names.get(row[0], ""), str(row[1]), str(row[2] or "")))
        result, status, reason = rows[0] if rows else (None, "no-result", None)
        results.append(
            {
                "test_case": test_case.id,
                "title": test_case.title,
                "verifies": ids_of(repository, _VERIFIES, {"t": test_case.node}),
                "result": names.get(result) if result is not None else None,
                "status": str(status),
                "reason": str(reason or ""),
            }
        )
    return {"artifact": {"id": artifact.id, "kind": artifact.kind}, "mode": "recorded", "results": results}
