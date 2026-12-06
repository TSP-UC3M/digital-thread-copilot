"""Proposals of new artifacts, written only after confirmation (plan steps H4 and H5; FR-GEN-01, FR-GEN-02,
FR-GEN-04, FR-GRD-02).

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

from digital_thread_copilot.copilot.agent import NO_SUPPORTING_ARTIFACT, Profile
from digital_thread_copilot.copilot.commands import Command
from digital_thread_copilot.copilot.ports import ToolCall
from digital_thread_copilot.core.graph import GraphRepository
from digital_thread_copilot.core.tools import TOOLS, ToolError, call, generation_tools
from digital_thread_copilot.core.tools import propose_architecture as architecture

SCHEMA_NAME = "test-cases.schema.json"
"""Name of the schema file, next to the test case file (ADR-0005)."""

TEST_CASES_FILE = Path("tests") / "test-cases.yaml"
MODEL_FILE = Path("model") / "gpca.sysml"
"""Files of a case study folder (`data/gpca` or its working copy) that the proposals write to."""

GENERATION = "generation"
GENERATION_SYSTEM_MESSAGE = (
    "You are an engineering assistant for a digital thread made of requirements, model elements and test "
    "cases. You draft new artifacts with your tools; nothing is written until the engineer confirms it. Never "
    "answer from memory.\n"
    "To propose an architecture for requirements: (1) read each requirement with the tool trace; (2) you must "
    "then call propose_architecture, with the requirement identifiers and the parts you propose, each part "
    "named in UpperCamelCase, described in one sentence from the requirement texts, and listing the "
    "requirements it satisfies, so that every requirement is satisfied by at least one part. Example of "
    'arguments: {"requirements": ["GPCA-R01"], "parts": [{"name": "DeliveryInterlock", "doc": "Stops the '
    'delivery unless the pump is in therapy.", "satisfies": ["GPCA-R01"]}]}. (3) If the tool returns errors, '
    "correct the parts and call it again. (4) Answer with a short summary of the proposed parts and the "
    "requirements they satisfy. A request of architecture on requirements that exist is always answered with "
    "propose_architecture.\n"
    "To draft a test case for a requirement without test, call draft_test_case. For a traceability report, "
    "call traceability_report.\n"
    "Cite identifiers exactly as the tools return them. Only if a requirement does not exist, or if the "
    f"request is not about the artifacts, reply exactly: {NO_SUPPORTING_ARTIFACT} Do not modify files and do "
    "not run commands."
)
"""System message of the profile `generation` (decision H5-T); the default profile keeps the one of H2."""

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


@dataclass(frozen=True)
class AddArchitecture:
    """Command: add a validated architecture snippet to the SysML v2 model (protocol `copilot.commands.Command`)."""

    snippet: str
    parts: tuple[str, ...]
    requirements: tuple[str, ...]
    model_file: Path
    action: str = "add architecture"

    @property
    def artifact(self) -> str:
        return ", ".join(self.parts)

    def describe(self) -> str:
        """The snippet as it will be written, with the requirements it satisfies and the file it goes to."""
        return (
            f"Add the part definitions {self.artifact} satisfying {', '.join(self.requirements)} "
            f"to {self.model_file.name}:\n{self.snippet}"
        )

    def execute(self) -> None:
        """Add the snippet at the end of the package, keeping the rest of the file; refuse if it does not parse."""
        with self.model_file.open(encoding="utf-8", newline="") as file:
            before = file.read()
        taken = [part for part in self.parts if f"<'{part}'>" in before]
        if taken:
            raise ToolError(f"{', '.join(taken)} already in {self.model_file.name}; propose again")
        newline = "\r\n" if "\r\n" in before else "\n"
        after = architecture.insert(before.replace("\r\n", "\n"), self.snippet)
        try:
            architecture.parse(after)
        except ValueError as error:  # the model changed since the snippet was validated
            raise ToolError(f"{self.model_file.name} would not parse: {error}") from error
        with self.model_file.open("w", encoding="utf-8", newline="") as file:
            file.write(after.replace("\n", newline))


def propose_architecture(
    repository: GraphRepository,
    requirements: list[str],
    parts: list[Mapping[str, Any]],
    model_file: Path,
) -> AddArchitecture:
    """Validate an architecture for `requirements` and return the command that writes it after confirmation.

    `parts` are the parts proposed by the model (name, doc, satisfies). Raises ToolError for an identifier
    that is not a requirement of the graph, and ProposalError for a snippet that does not pass the checks.
    """
    model_file = Path(model_file)
    tools = generation_tools({}, model_file.read_text(encoding="utf-8"))
    result = call(repository, architecture.NAME, {"requirements": requirements, "parts": parts}, tools)
    if not result["proposed"]:
        raise ProposalError(", ".join(requirements), result["errors"])
    return architecture_command(result, model_file)


def architecture_command(result: Mapping[str, Any], model_file: Path) -> AddArchitecture:
    """The command of an accepted result of the tool `propose_architecture`."""
    parts = tuple(part["id"] for part in result["parts"])
    return AddArchitecture(result["snippet"], parts, tuple(result["requirements"]), Path(model_file))


def generation_profile(case_study: Path) -> Profile:
    """The profile `generation` on a case study folder: the 5 tools of H1 and the generation tools.

    The tools are bound to the files of the folder as they are now: after a confirmed write, build the profile
    again with the new repository (the chat of step H8 does both).
    """
    case_study = Path(case_study)
    test_cases_file = case_study / TEST_CASES_FILE
    model_file = case_study / MODEL_FILE
    schema = json.loads((test_cases_file.parent / SCHEMA_NAME).read_text(encoding="utf-8"))
    tools = {**TOOLS, **generation_tools(schema, model_file.read_text(encoding="utf-8"))}

    def proposal(tool_call: ToolCall) -> Command | None:
        result = tool_call.result
        if result is None or not result.get("proposed"):
            return None
        if tool_call.name == architecture.NAME:
            return architecture_command(result, model_file)
        if tool_call.name == "draft_test_case":
            return AddTestCase(result["test_case"], test_cases_file, schema)
        return None

    return Profile(GENERATION, GENERATION_SYSTEM_MESSAGE, tools, proposal)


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
