"""Draft test case tool (plan step H4, FR-GEN-01 and FR-GEN-04).

Drafts a test case for a requirement that no test case verifies, and validates the draft against the schema
of the test cases before proposing it. The steps come from the model when it gives them; otherwise they are
derived from the text of the requirement, written in the form "While|When <condition>, the <system> shall
<response>." (schema of data/gpca/requirements.yaml). An invalid draft is not proposed: the result carries
the errors, so that the agent can show them or correct the draft.

The tool only reads the graph. Writing an accepted draft to the test case file needs the confirmation of the
engineer and goes through `copilot.commands` (plan step H3), not through this tool.
"""

import re
from collections.abc import Mapping
from functools import partial
from typing import Any

import jsonschema

from digital_thread_copilot.core.graph import GraphRepository
from digital_thread_copilot.core.tools.artifacts import IDENTIFIER, ToolError, find, ids_of

NAME = "draft_test_case"
DESCRIPTION = (
    "Draft a test case for a requirement that no test case verifies, validated against the test case schema. "
    "Give title, given, when and then to propose your own wording; omit them to derive the steps from the "
    "requirement text. Nothing is written: an accepted draft is proposed to the engineer for confirmation."
)
_STEP = {"type": "string", "maxLength": 400}
INPUT_SCHEMA = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "title": "draft_test_case input",
    "type": "object",
    "properties": {
        "requirement": {**IDENTIFIER, "description": "Identifier of a requirement without test (GPCA-R10)"},
        "title": {"type": "string", "maxLength": 120, "description": "Optional, short title of the test case"},
        "given": {**_STEP, "description": "Optional, initial state, one sentence ending with a full stop"},
        "when": {**_STEP, "description": "Optional, stimulus or observation, one sentence ending with a full stop"},
        "then": {**_STEP, "description": "Optional, expected result, one sentence ending with a full stop"},
    },
    "required": ["requirement"],
    "additionalProperties": False,
}
OUTPUT_SCHEMA = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "title": "draft_test_case output",
    "type": "object",
    "properties": {
        "requirement": IDENTIFIER,
        "proposed": {"type": "boolean"},
        "test_case": {"type": "object"},
        "errors": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["requirement", "proposed", "test_case", "errors"],
    "additionalProperties": False,
}

_VERIFIED_BY = "SELECT ?t WHERE { ?t dtc:verifies ?r }"
_TEST_CASES = "SELECT ?t WHERE { ?t a dtc:TestCase }"
_REQUIREMENT = re.compile(
    r"^(?P<keyword>While|When) (?P<condition>.+?), "
    r"the (?P<system>\w+(?: \w+){0,2}) shall (?P<response>.+)$"
)
_TEST_ID = re.compile(r"^(?P<prefix>.+-T)(?P<number>\d+)$")


def test_case_schema(test_cases_schema: Mapping[str, Any]) -> Mapping[str, Any]:
    """Schema of one test case, taken from the schema of the test case file (`test_cases.items`)."""
    return test_cases_schema["properties"]["test_cases"]["items"]


def run(
    repository: GraphRepository,
    requirement: str,
    title: str | None = None,
    given: str | None = None,
    when: str | None = None,
    then: str | None = None,
    *,
    schema: Mapping[str, Any],
) -> dict:
    """Draft and validate a test case for `requirement`; `schema` is the schema of the test case file."""
    artifact = find(repository, requirement, ("requirement",))
    verified_by = ids_of(repository, _VERIFIED_BY, {"r": artifact.node})
    if verified_by:
        raise ToolError(f"{requirement} is already verified by {', '.join(verified_by)}; no draft is needed")
    derived = derive_steps(artifact.text)
    test_case = {
        "id": next_test_case_id(repository),
        "title": title if title is not None else derived["title"],
        "verifies": [requirement],
        "given": given if given is not None else derived["given"],
        "when": when if when is not None else derived["when"],
        "then": then if then is not None else derived["then"],
    }
    validator = jsonschema.Draft7Validator(test_case_schema(schema))
    errors = [
        f"{'/'.join(map(str, error.absolute_path)) or 'test case'}: {error.message}"
        for error in sorted(validator.iter_errors(test_case), key=lambda error: list(error.absolute_path))
    ]
    return {"requirement": requirement, "proposed": not errors, "test_case": test_case, "errors": errors}


def bind(schema: Mapping[str, Any]):
    """The function of the tool with the schema of the test case file, as `core.tools.call` runs it."""
    return partial(run, schema=schema)


def derive_steps(text: str) -> dict[str, str]:
    """Title and steps derived from a requirement "While|When <condition>, the <system> shall <response>."."""
    match = _REQUIREMENT.match(text.strip())
    if match is None:
        raise ToolError("the requirement text does not have the form 'While|When ..., the <system> shall ...'")
    condition, system, response = match["condition"], match["system"], match["response"].rstrip(".")
    verb, _, rest = response.partition(" ")
    then = _sentence(f"the {system} {_third_person(verb)} {rest}".rstrip())
    if match["keyword"] == "While":
        return {
            "title": _title(response),
            "given": _sentence(condition),
            "when": f"The behaviour of the {system} is observed for one minute.",
            "then": then,
        }
    return {
        "title": _title(response),
        "given": f"The {system} is running.",
        "when": _sentence(condition),
        "then": then,
    }


def next_test_case_id(repository: GraphRepository) -> str:
    """The identifier after the highest test case identifier of the graph (GPCA-T12 gives GPCA-T13)."""
    numbered = [match for match in map(_TEST_ID.match, ids_of(repository, _TEST_CASES, {})) if match]
    if not numbered:
        raise ToolError("no numbered test case in the graph to derive an identifier from")
    last = max(numbered, key=lambda match: int(match["number"]))
    width = len(last["number"])
    return f"{last['prefix']}{int(last['number']) + 1:0{width}d}"


def _sentence(text: str) -> str:
    text = text.strip().rstrip(".")
    return f"{text[:1].upper()}{text[1:]}."


def _title(response: str) -> str:
    words = response.split(",")[0].split()
    return _sentence(" ".join(words[:10])).rstrip(".")


def _third_person(verb: str) -> str:
    if verb.endswith(("s", "sh", "ch", "x", "z", "o")):
        return f"{verb}es"
    if verb.endswith("y") and verb[-2:-1] not in "aeiou":
        return f"{verb[:-1]}ies"
    return f"{verb}s"
