"""Traceability report tool (plan step H5, FR-GEN-03).

Deterministic: for a set of requirements, each requirement with the model elements that satisfy it, the test
cases that verify it and the last recorded result of each test case, read from the graph only. The links are
also given in the form of the reference links of step D5 (`data/gpca/gold-links.csv`: source, relation,
target), so that the report can be compared with them, and the whole report as a Markdown table.
"""

from collections.abc import Sequence

from digital_thread_copilot.core.graph import GraphRepository
from digital_thread_copilot.core.tools.artifacts import IDENTIFIER, find, identifiers, ids_of

NAME = "traceability_report"
DESCRIPTION = (
    "Write the traceability report of a set of requirements: for each requirement, the model elements that "
    "satisfy it, the test cases that verify it and the last recorded result of each test case, with the list "
    "of links and the report as a Markdown table."
)
_ARTIFACT = {
    "type": "object",
    "properties": {"id": IDENTIFIER, "title": {"type": "string"}},
    "required": ["id", "title"],
    "additionalProperties": False,
}
INPUT_SCHEMA = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "title": "traceability_report input",
    "type": "object",
    "properties": {
        "requirements": {
            "type": "array",
            "items": IDENTIFIER,
            "minItems": 1,
            "maxItems": 50,
            "uniqueItems": True,
            "description": "Identifiers of the requirements of the report, for example GPCA-R01",
        }
    },
    "required": ["requirements"],
    "additionalProperties": False,
}
OUTPUT_SCHEMA = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "title": "traceability_report output",
    "type": "object",
    "properties": {
        "requirements": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "id": IDENTIFIER,
                    "title": {"type": "string"},
                    "model_elements": {"type": "array", "items": _ARTIFACT},
                    "test_cases": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "id": IDENTIFIER,
                                "title": {"type": "string"},
                                "result": {"oneOf": [IDENTIFIER, {"type": "null"}]},
                                "status": {"type": "string"},
                            },
                            "required": ["id", "title", "result", "status"],
                            "additionalProperties": False,
                        },
                    },
                },
                "required": ["id", "title", "model_elements", "test_cases"],
                "additionalProperties": False,
            },
        },
        "links": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "source": IDENTIFIER,
                    "relation": {"enum": ["satisfies", "verifies"]},
                    "target": IDENTIFIER,
                },
                "required": ["source", "relation", "target"],
                "additionalProperties": False,
            },
        },
        "markdown": {"type": "string"},
    },
    "required": ["requirements", "links", "markdown"],
    "additionalProperties": False,
}
_SATISFIED_BY = "SELECT ?e WHERE { ?e dtc:satisfies ?r }"
_VERIFIED_BY = "SELECT ?t WHERE { ?t dtc:verifies ?r }"
_RESULT = "SELECT ?result ?status WHERE { ?result dtc:reportsOn ?t ; oslc_qm:status ?status }"
NO_RESULT = "no-result"


def run(repository: GraphRepository, requirements: Sequence[str]) -> dict:
    names = identifiers(repository)
    rows = []
    for requirement in requirements:
        artifact = find(repository, requirement, ("requirement",))
        elements = [
            find(repository, e, ("model_element",)) for e in ids_of(repository, _SATISFIED_BY, {"r": artifact.node})
        ]
        test_cases = []
        for test_case_id in ids_of(repository, _VERIFIED_BY, {"r": artifact.node}):
            test_case = find(repository, test_case_id, ("test_case",))
            results = sorted(
                (
                    (names.get(result, ""), str(status))
                    for result, status in repository.select(_RESULT, {"t": test_case.node})
                ),
            )
            result, status = results[0] if results else (None, NO_RESULT)
            test_cases.append(
                {"id": test_case.id, "title": test_case.title, "result": result or None, "status": status}
            )
        rows.append(
            {
                "id": artifact.id,
                "title": artifact.title,
                "model_elements": [{"id": e.id, "title": e.title} for e in elements],
                "test_cases": test_cases,
            }
        )
    links = [
        {"source": element["id"], "relation": "satisfies", "target": row["id"]}
        for row in rows
        for element in row["model_elements"]
    ] + [
        {"source": test["id"], "relation": "verifies", "target": row["id"]}
        for row in rows
        for test in row["test_cases"]
    ]
    return {"requirements": rows, "links": links, "markdown": markdown(rows)}


def markdown(rows: Sequence[dict]) -> str:
    """The report as a Markdown table, one line per requirement."""
    lines = [
        "| Requirement | Model elements | Test cases | Last recorded result |",
        "| --- | --- | --- | --- |",
    ]
    for row in rows:
        elements = ", ".join(f"{e['id']} {e['title']}" for e in row["model_elements"]) or "none"
        tests = ", ".join(f"{t['id']} {t['title']}" for t in row["test_cases"]) or "none"
        results = ", ".join(f"{t['result'] or t['id']}: {t['status']}" for t in row["test_cases"]) or "none"
        lines.append(f"| {row['id']} {row['title']} | {elements} | {tests} | {results} |")
    return "\n".join(lines) + "\n"
