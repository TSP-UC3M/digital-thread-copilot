"""Proposals of new artifacts, written only after confirmation (plan steps H4 and H5; FR-GEN-01, FR-GEN-02,
FR-GEN-04, FR-GRD-02).

`propose_test_case` drafts a test case with the tool `draft_test_case` of `core.tools` (validated against the
schema of the test case file before it is proposed) and returns a command `AddTestCase` for
`copilot.commands.Commands.run`: the engineer sees the draft (`describe`) and confirms it; only then is the
draft appended to the test case file (`execute`). The path of the file is an argument, so that tests write
to a copy and never to `data/`. After the write, a new ingestion of the file puts the test case in the graph.

An architecture is proposed one part per call of the tool `propose_architecture` (flat input, plan step X13);
`assemble_architecture` joins the accepted parts of a turn into one command `AddArchitecture`, which the
profile gives as the proposal of the turn.

`copilot_profile` binds the single agent (plan step X7) to the files of a case study: every tool, the one
system message of `copilot.agent`, and the proposals of the turn. `generation_profile` is the same profile,
kept under its v1 name for the `/architecture` shortcut of the chat.
"""

import json
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import jsonschema
import yaml

from digital_thread_copilot.copilot.agent import SYSTEM_MESSAGE, Profile
from digital_thread_copilot.copilot.commands import Command
from digital_thread_copilot.copilot.ports import ToolCall
from digital_thread_copilot.core.graph import GraphRepository
from digital_thread_copilot.core.tools import ToolError, agent_tools, call, generation_tools
from digital_thread_copilot.core.tools import propose_architecture as architecture

SCHEMA_NAME = "test-cases.schema.json"
"""Name of the schema file, next to the test case file (ADR-0005)."""

TEST_CASES_FILE = Path("tests") / "test-cases.yaml"
"""Test case file of a case study folder (`data/gpca` or its working copy) that the proposals write to."""

COPILOT = "copilot"
GENERATION = COPILOT
"""Name of the profile of the single agent (plan step X7); `GENERATION` is its v1 name (decision H5-T)."""

GENERATION_SYSTEM_MESSAGE = SYSTEM_MESSAGE
"""Since plan step X7 the profile has the one system message of the agent, which says when to draft a test
case and when to propose an architecture; this name is kept for the code written against version 1."""

STEP_FIELDS = ("title", "given", "when", "then")


def model_path(case_study: Path) -> Path:
    """The SysML v2 model of a case study folder: the only `.sysml` file of its folder `model`."""
    models = sorted((case_study / "model").glob("*.sysml"))
    if len(models) != 1:
        raise ValueError(f"{case_study}: expected one .sysml file in model/, found {len(models)}")
    return models[0]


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

    `parts` are the parts proposed by the model (name, doc, satisfies). Each part goes through one call of the
    tool, as the agent makes it, then the parts are assembled. Raises ToolError for an identifier that is not a
    requirement of the graph or for an invalid part, and ProposalError for a proposal that does not pass the
    checks (every requirement satisfied, no part satisfying another requirement, free names, parse).
    """
    model_file = Path(model_file)
    model = model_file.read_text(encoding="utf-8")
    tools = generation_tools({}, model)
    accepted = [call(repository, architecture.NAME, _flat(part), tools)["part"] for part in parts]
    result = architecture.assemble(accepted, model, requirements)
    if not result["proposed"]:
        raise ProposalError(", ".join(requirements), result["errors"])
    return architecture_command(result, model_file)


def assemble_architecture(calls: Sequence[ToolCall], model: str, model_file: Path) -> tuple[AddArchitecture, ...]:
    """The accepted calls of `propose_architecture` of one turn joined into one proposal, or none.

    A later accepted call with the name of an earlier part replaces it (the model corrected that part). No
    proposal when no part was accepted or when the joined parts do not pass the checks of
    `propose_architecture.assemble`.
    """
    parts: dict[str, Mapping[str, Any]] = {}
    for tool_call in calls:
        result = tool_call.result
        if tool_call.name == architecture.NAME and result is not None and result.get("proposed"):
            parts.pop(result["part"]["name"], None)
            parts[result["part"]["name"]] = result["part"]
    if not parts:
        return ()
    result = architecture.assemble(list(parts.values()), model)
    return (architecture_command(result, model_file),) if result["proposed"] else ()


def architecture_command(result: Mapping[str, Any], model_file: Path) -> AddArchitecture:
    """The command of an accepted result of the tool `propose_architecture`."""
    parts = tuple(part["id"] for part in result["parts"])
    return AddArchitecture(result["snippet"], parts, tuple(result["requirements"]), Path(model_file))


def copilot_profile(case_study: Path) -> Profile:
    """The single agent on a case study folder (plan step X7): every tool, one system message, the proposals.

    The reading tools of `TOOLS`, then `draft_test_case` (bound to the schema of the test case file),
    `traceability_report` and `propose_architecture` (bound to the SysML v2 model). An accepted draft becomes
    an `AddTestCase`, the accepted parts of the turn one `AddArchitecture`. The tools are bound to the files of
    the folder as they are now: after a confirmed write, build the profile again with the new repository (the
    chat of step H8 does both).
    """
    case_study = Path(case_study)
    test_cases_file = case_study / TEST_CASES_FILE
    model_file = model_path(case_study)
    schema = json.loads((test_cases_file.parent / SCHEMA_NAME).read_text(encoding="utf-8"))
    model = model_file.read_text(encoding="utf-8")
    tools = agent_tools(schema, model)

    def proposal(tool_call: ToolCall) -> Command | None:
        result = tool_call.result
        if result is None or not result.get("proposed"):
            return None
        if tool_call.name == "draft_test_case":
            return AddTestCase(result["test_case"], test_cases_file, schema)
        return None  # an architecture is made of the parts of the turn: see assemble_architecture

    def assemble(calls: Sequence[ToolCall]) -> tuple[Command, ...]:
        return assemble_architecture(calls, model, model_file)

    return Profile(COPILOT, SYSTEM_MESSAGE, tools, proposal, assemble)


generation_profile = copilot_profile
"""The v1 name of `copilot_profile` (plan step H5), used by the `/architecture` shortcut of the chat."""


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


def _flat(part: Mapping[str, Any]) -> dict[str, str]:
    """The arguments of one call of `propose_architecture` for a part given as name, doc and satisfies."""
    return {"name": part["name"], "description": part["doc"], "requirements": ", ".join(part["satisfies"])}


def _entry(test_case: Mapping[str, Any]) -> str:
    """One item of the list `test_cases`, in the style of the file: quoted strings, inline list."""

    def quoted(text: str) -> str:  # a JSON string is a valid double-quoted YAML scalar
        return json.dumps(text, ensure_ascii=False)

    lines = [f"  - id: {quoted(test_case['id'])}", f"    title: {quoted(test_case['title'])}"]
    lines.append(f"    verifies: [{', '.join(quoted(r) for r in test_case['verifies'])}]")
    lines += [f"    {key}: {quoted(test_case[key])}" for key in ("given", "when", "then")]
    return "\n".join(lines) + "\n"
