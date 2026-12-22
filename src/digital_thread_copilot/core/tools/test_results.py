"""Test execution tool (FR-TOOL-04): the results of the test cases linked to an artifact.

The tool runs the linked test cases through the port `TestExecutor` (decision T7-A): on the GPCA case study,
the composition root binds an adapter that runs them on the executable reference model of the pump, and each
result is computed at the call (`mode` executed: passed, failed, or not-run for a test case without an
executable scenario). On a repository without an executor (a graph built by hand, for example in a test), the
tool returns the result recorded in the graph instead (`mode` recorded; a test skipped in JUnit XML is not-run
with its reason, decision G3-SKIP). Linked test cases: the test case itself, the test case of a test result,
the test cases that verify a requirement, and those that verify a requirement that a model element satisfies.
"""

from weakref import WeakKeyDictionary

from digital_thread_copilot.core.graph import GraphRepository
from digital_thread_copilot.core.ports import TestExecutor
from digital_thread_copilot.core.tools.artifacts import IDENTIFIER, KIND, find, identifiers, ids_of

NAME = "test_results"
DESCRIPTION = (
    "Return the result of each test case linked to an artifact (the test case itself, or the test cases that verify "
    "a requirement or the requirements of a model element). The linked test cases are run at each call: passed, "
    "failed, or not-run when one cannot be executed. For results over several artifacts, call it once per "
    "test case, requirement or model element, then combine the answers, counting each test case once even "
    "when it verifies several requirements."
)
STATUSES = ["failed", "no-result", "not-run", "passed"]
MODES = ["executed", "recorded"]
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
        "mode": {
            "enum": MODES,
            "description": "executed: run at the call through the test executor; recorded: read from the graph",
        },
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
_EXECUTORS: "WeakKeyDictionary[GraphRepository, TestExecutor]" = WeakKeyDictionary()


def bind(repository: GraphRepository, executor: TestExecutor) -> GraphRepository:
    """Run the test cases of `repository` through `executor` from now on; return the repository."""
    _EXECUTORS[repository] = executor
    return repository


def run(repository: GraphRepository, id: str) -> dict:
    artifact = find(repository, id)
    names = identifiers(repository)
    if artifact.kind == "test_case":
        linked = [artifact.id]
    else:
        linked = ids_of(repository, _LINKED[artifact.kind], {"x": artifact.node})
    executor = _EXECUTORS.get(repository)
    executed = dict(executor.execute(linked)) if executor is not None and linked else {}
    results = []
    for test_case_id in linked:
        test_case = find(repository, test_case_id, ("test_case",))
        rows = repository.select(_RESULT, {"t": test_case.node})
        rows = sorted(rows, key=lambda row: (names.get(row[0], ""), str(row[1]), str(row[2] or "")))
        result, status, reason = rows[0] if rows else (None, "no-result", None)
        if executor is not None:
            status, reason = executed.get(test_case_id, ("not-run", "no result from the test executor"))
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
    mode = "executed" if executor is not None else "recorded"
    return {"artifact": {"id": artifact.id, "kind": artifact.kind}, "mode": mode, "results": results}
