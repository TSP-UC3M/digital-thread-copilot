"""Change review tool (version 2, plan step X4): what to review and re-run when several artifacts change.

For each changed artifact, the tool returns the model elements, requirements and test cases it affects, with
the rules of the tool `impact` for a model element or a requirement. A changed test case affects the
requirements it verifies and is itself to re-run. Over the whole change, it returns the test cases to re-run
and the requirements that would be left without a test: requirements changed or affected by the change that
no test case verifies, so that no test run can show that they still hold.

Not in `TOOLS`: the default tools of the agent stay as they are, so that the replay recordings stay valid;
the profile `review` of `copilot.review` adds this tool (decision H5-T).
"""

from digital_thread_copilot.core.graph import GraphRepository
from digital_thread_copilot.core.tools import impact
from digital_thread_copilot.core.tools.artifacts import IDENTIFIER, find, ids_of

NAME = "change_review"
DESCRIPTION = (
    "Review a change of several artifacts at once: for each changed model element, requirement or test case, "
    "the model elements, requirements and test cases it affects; then all the test cases to re-run and the "
    "requirements left without a test. Call it once with every changed identifier."
)
CHANGEABLE = ("model_element", "requirement", "test_case")
MAX_CHANGED = 50
INPUT_SCHEMA = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "title": "change_review input",
    "type": "object",
    "properties": {
        "changed": {
            "type": "array",
            "items": IDENTIFIER,
            "minItems": 1,
            "maxItems": MAX_CHANGED,
            "uniqueItems": True,
            "description": "Identifiers of the changed model elements, requirements or test cases (GPCA-ME03)",
        },
    },
    "required": ["changed"],
    "additionalProperties": False,
}
_IDS = {"type": "array", "items": IDENTIFIER, "uniqueItems": True}
_UNTESTED = {
    "type": "array",
    "items": {
        "type": "object",
        "properties": {"id": IDENTIFIER, "title": {"type": "string"}},
        "required": ["id", "title"],
        "additionalProperties": False,
    },
}
OUTPUT_SCHEMA = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "title": "change_review output",
    "type": "object",
    "properties": {
        "changes": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "id": IDENTIFIER,
                    "kind": {"enum": list(CHANGEABLE)},
                    "model_elements": _IDS,
                    "requirements": _IDS,
                    "test_cases": _IDS,
                    "requirements_without_test": _IDS,
                },
                "required": ["id", "kind", "model_elements", "requirements", "test_cases", "requirements_without_test"],
                "additionalProperties": False,
            },
        },
        "test_cases_to_rerun": _IDS,
        "requirements_without_test": _UNTESTED,
    },
    "required": ["changes", "test_cases_to_rerun", "requirements_without_test"],
    "additionalProperties": False,
}
_VERIFIED = "SELECT ?r WHERE { ?x dtc:verifies ?r . ?r a dtc:Requirement }"
_UNVERIFIED = "SELECT ?r WHERE { ?r a dtc:Requirement . FILTER NOT EXISTS { ?t dtc:verifies ?r } }"


def run(repository: GraphRepository, changed: list[str]) -> dict:
    artifacts = [find(repository, identifier, CHANGEABLE) for identifier in changed]
    unverified = set(ids_of(repository, _UNVERIFIED, {}))
    changes = []
    for artifact in artifacts:
        if artifact.kind == "test_case":
            elements: list[str] = []
            requirements = ids_of(repository, _VERIFIED, {"x": artifact.node})
            tests = [artifact.id]
            reviewed = requirements
        else:
            affected = impact.run(repository, artifact.id)
            elements, requirements, tests = (affected[key] for key in ("model_elements", "requirements", "test_cases"))
            reviewed = [*requirements, artifact.id] if artifact.kind == "requirement" else requirements
        changes.append(
            {
                "id": artifact.id,
                "kind": artifact.kind,
                "model_elements": elements,
                "requirements": requirements,
                "test_cases": tests,
                "requirements_without_test": sorted(set(reviewed) & unverified),
            }
        )
    rerun = sorted({test for change in changes for test in change["test_cases"]})
    untested = sorted({requirement for change in changes for requirement in change["requirements_without_test"]})
    return {
        "changes": changes,
        "test_cases_to_rerun": rerun,
        "requirements_without_test": [{"id": gap, "title": find(repository, gap).title} for gap in untested],
    }
