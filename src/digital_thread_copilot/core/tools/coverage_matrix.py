"""Coverage matrix tool (plan step A2 of version 2): the test cases of every requirement, counted.

For every requirement of the graph, or for a given list of requirement identifiers, the tool returns the test
cases that verify it, their number, and the result recorded in the graph for each (status of the JUnit XML
results, as `test_results` returns it without a test executor; a skipped test is not-run, decision G3-SKIP).
Nothing is run. One call gives the whole table, so that a counting or comparison question ("which requirement
has the most test cases", "how many requirements have no test") needs one call instead of one call per
requirement. Not in `TOOLS` yet: registering it changes the replay fingerprints (plan of version 2, step A3).
"""

from digital_thread_copilot.core.graph import GraphRepository
from digital_thread_copilot.core.tools.artifacts import IDENTIFIER, find, identifiers, ids_of
from digital_thread_copilot.core.tools.test_results import STATUSES

NAME = "coverage_matrix"
DESCRIPTION = (
    "Return, for every requirement (or for the requirements given in ids), the test cases that verify it, their "
    "count and the result recorded for each (passed, failed, not-run or no-result; nothing is run), with totals. "
    "Use it for counting and comparison questions over several requirements: how many test cases verify each "
    "requirement, which requirement has the most or the fewest, which have none, which have a failed test."
)
_COUNTS = {
    "type": "object",
    "properties": {status: {"type": "integer", "minimum": 0} for status in STATUSES},
    "required": STATUSES,
    "additionalProperties": False,
}
INPUT_SCHEMA = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "title": "coverage_matrix input",
    "type": "object",
    "properties": {
        "ids": {
            "anyOf": [{"type": "array", "items": IDENTIFIER, "minItems": 1, "uniqueItems": True}, {"type": "null"}],
            "description": "Optional, requirement identifiers (GPCA-R01, GPCA-R04); null or absent: all requirements",
        },
    },
    "additionalProperties": False,
}
OUTPUT_SCHEMA = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "title": "coverage_matrix output",
    "type": "object",
    "properties": {
        "requirements": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "id": IDENTIFIER,
                    "title": {"type": "string"},
                    "count": {"type": "integer", "minimum": 0},
                    "statuses": _COUNTS,
                    "test_cases": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "test_case": IDENTIFIER,
                                "title": {"type": "string"},
                                "result": {"anyOf": [IDENTIFIER, {"type": "null"}]},
                                "status": {"enum": STATUSES},
                            },
                            "required": ["test_case", "title", "result", "status"],
                            "additionalProperties": False,
                        },
                    },
                },
                "required": ["id", "title", "count", "statuses", "test_cases"],
                "additionalProperties": False,
            },
        },
        "totals": {
            "type": "object",
            "properties": {
                "requirements": {"type": "integer", "minimum": 0},
                "verified": {"type": "integer", "minimum": 0},
                "not_verified": {"type": "integer", "minimum": 0},
                "test_cases": {"type": "integer", "minimum": 0},
                "statuses": _COUNTS,
            },
            "required": ["requirements", "verified", "not_verified", "test_cases", "statuses"],
            "additionalProperties": False,
        },
    },
    "required": ["requirements", "totals"],
    "additionalProperties": False,
}
_REQUIREMENTS = "SELECT ?r WHERE { ?r a dtc:Requirement }"
_VERIFIED_BY = "SELECT ?t WHERE { ?t dtc:verifies ?r }"
_RESULT = "SELECT ?result ?status WHERE { ?result dtc:reportsOn ?t ; oslc_qm:status ?status }"


def _counts(statuses: list[str]) -> dict[str, int]:
    return {status: statuses.count(status) for status in STATUSES}


def run(repository: GraphRepository, ids: list[str] | None = None) -> dict:
    if ids is None:
        ids = ids_of(repository, _REQUIREMENTS, {})
    requirements = [find(repository, identifier, ("requirement",)) for identifier in ids]
    names = identifiers(repository)
    entries, seen = [], {}
    for requirement in requirements:
        test_cases = []
        for test_case_id in ids_of(repository, _VERIFIED_BY, {"r": requirement.node}):
            if test_case_id not in seen:
                test_case = find(repository, test_case_id, ("test_case",))
                rows = sorted(repository.select(_RESULT, {"t": test_case.node}), key=lambda row: names.get(row[0], ""))
                result, status = rows[0] if rows else (None, "no-result")
                seen[test_case_id] = {
                    "test_case": test_case_id,
                    "title": test_case.title,
                    "result": names.get(result) if result is not None else None,
                    "status": str(status),
                }
            test_cases.append(dict(seen[test_case_id]))
        entries.append(
            {
                "id": requirement.id,
                "title": requirement.title,
                "count": len(test_cases),
                "statuses": _counts([entry["status"] for entry in test_cases]),
                "test_cases": test_cases,
            }
        )
    verified = sum(1 for entry in entries if entry["count"])
    return {
        "requirements": entries,
        "totals": {
            "requirements": len(entries),
            "verified": verified,
            "not_verified": len(entries) - verified,
            "test_cases": len(seen),
            "statuses": _counts([entry["status"] for entry in seen.values()]),
        },
    }
