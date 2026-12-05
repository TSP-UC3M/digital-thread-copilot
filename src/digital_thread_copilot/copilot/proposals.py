"""Proposals of new artifacts, written only after confirmation (plan step H4, FR-GEN-01, FR-GEN-04, FR-GRD-02).

`propose_test_case` drafts a test case with the tool `draft_test_case` of `core.tools` (validated against the
schema of the test case file before it is proposed) and returns a command `AddTestCase` for
`copilot.commands.Commands.run`: the engineer sees the draft (`describe`) and confirms it; only then is the
draft appended to the test case file (`execute`). The path of the file is an argument, so that tests write
to a copy and never to `data/`. After the write, a new ingestion of the file puts the test case in the graph.
"""

import json
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import jsonschema
import yaml

from digital_thread_copilot.core.graph import GraphRepository
from digital_thread_copilot.core.tools import ToolError, call, generation_tools

SCHEMA_NAME = "test-cases.schema.json"
"""Name of the schema file, next to the test case file (ADR-0005)."""

STEP_FIELDS = ("title", "given", "when", "then")


class ProposalError(ValueError):
    """The draft is invalid and is not proposed; the message lists the errors of the schema (FR-GEN-04)."""

    def __init__(self, requirement: str, errors: list[str]) -> None:
        super().__init__(f"draft for {requirement} not proposed: " + "; ".join(errors))
        self.requirement = requirement
        self.errors = errors


@dataclass(frozen=True)
class AddTestCase:
    """Command: append one validated test case to the test case file (protocol `copilot.commands.Command`)."""

    test_case: Mapping[str, Any]
    test_cases_file: Path
    schema: Mapping[str, Any] = field(repr=False)
    action: str = "add test case"

    @property
    def artifact(self) -> str:
        return str(self.test_case["id"])

    def describe(self) -> str:
        """The draft as it will be written, in YAML, with the file it goes to."""
        entry = yaml.safe_dump([dict(self.test_case)], sort_keys=False, allow_unicode=True, width=1000)
        return f"Add test case {self.artifact} to {self.test_cases_file.name}:\n{entry}"

    def execute(self) -> None:
        """Append the draft at the end of the file, keeping its comments; refuse if the result is invalid."""
        before = self.test_cases_file.read_text(encoding="utf-8")
        document = yaml.safe_load(before)
        if any(item["id"] == self.artifact for item in document["test_cases"]):
            raise ToolError(f"{self.artifact} is already in {self.test_cases_file.name}; draft again")
        after = before + ("" if before.endswith("\n") else "\n") + _entry(self.test_case)
        try:
            jsonschema.validate(yaml.safe_load(after), self.schema)
        except jsonschema.ValidationError as error:  # the file changed since the draft was validated
            raise ToolError(f"{self.test_cases_file.name} would not be valid: {error.message}") from error
        self.test_cases_file.write_text(after, encoding="utf-8")


def propose_test_case(
    repository: GraphRepository,
    requirement: str,
    test_cases_file: Path,
    steps: Mapping[str, str] | None = None,
) -> AddTestCase:
    """Draft a test case for `requirement` and return the command that writes it after confirmation.

    `steps` may give the wording of the model (`title`, `given`, `when`, `then`); without it the steps are
    derived from the requirement text. Raises ToolError for a requirement that already has a test or that is
    not in the graph, and ProposalError for a draft that does not pass the schema.
    """
    test_cases_file = Path(test_cases_file)
    schema = json.loads((test_cases_file.parent / SCHEMA_NAME).read_text(encoding="utf-8"))
    arguments = {"requirement": requirement, **{k: v for k, v in (steps or {}).items() if k in STEP_FIELDS}}
    result = call(repository, "draft_test_case", arguments, generation_tools(schema))
    if not result["proposed"]:
        raise ProposalError(requirement, result["errors"])
    return AddTestCase(result["test_case"], test_cases_file, schema)


def _entry(test_case: Mapping[str, Any]) -> str:
    """One item of the list `test_cases`, in the style of the file: quoted strings, inline list."""

    def quoted(text: str) -> str:  # a JSON string is a valid double-quoted YAML scalar
        return json.dumps(text, ensure_ascii=False)

    lines = [f"  - id: {quoted(test_case['id'])}", f"    title: {quoted(test_case['title'])}"]
    lines.append(f"    verifies: [{', '.join(quoted(r) for r in test_case['verifies'])}]")
    lines += [f"    {key}: {quoted(test_case[key])}" for key in ("given", "when", "then")]
    return "\n".join(lines) + "\n"
