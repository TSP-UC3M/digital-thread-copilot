"""Propose architecture tool (plan step H5, FR-GEN-02; flat input of version 2, plan step X13).

Drafts a SysML v2 architecture for one or several requirements, one part at a time: one call of the tool
proposes one part, with flat string arguments only (a name, a one-sentence description and the identifiers of
the requirements it satisfies, separated by commas), so that a small local model can write the call. The tool
checks the part alone against the model: every requirement is a requirement of the graph with a requirement
usage in the model, the name is free in the model, and the model with the snippet of this one part parses with
0 error with the SysML v2 parser of step D3 (sysmlpy). An invalid part is not proposed: the result carries the
errors, so that the agent can correct it. The result gives no identifier of a new model element: the
identifiers are given when the parts are assembled.

`assemble` joins the accepted parts of a turn into one proposal: one part definition and one part per proposed
component, numbered from the next free short name of the model (highest GPCA-ME number + 1), and one `satisfy`
per requirement and component that satisfies it; the joined snippet is validated again (names proposed twice,
requirements left without a part when the requirements of the proposal are given, parse with 0 error).

The snippet stays inside what the ingestion of step G2 reads (part definitions with a short name, parts at the
level of the package, satisfy relationships; fallback T1-FG), so that the new parts and their links appear in
the graph after a confirmed write and a new ingestion. The tool only reads the graph and the text of the
model: the write needs the confirmation of the engineer and goes through `copilot.commands` (plan step H3).
"""

import re
from collections.abc import Mapping, Sequence
from functools import partial
from typing import Any

import sysmlpy

from digital_thread_copilot.core.graph import GraphRepository
from digital_thread_copilot.core.tools.artifacts import IDENTIFIER, ToolError, find

NAME = "propose_architecture"
DESCRIPTION = (
    "Propose one part of an architecture for one or several requirements: call it once per part, with the name "
    "of the part in UpperCamelCase, a one-sentence description written from the requirement texts returned by "
    "the tools, and the identifiers of the requirements the part satisfies, separated by commas. The tool "
    "checks the part against the SysML v2 model; the accepted parts of your answer are joined into one "
    "proposal, numbered GPCA-ME<n>. Nothing is written: the proposal is shown to the engineer for confirmation."
)
_ID = IDENTIFIER["pattern"].strip("^$")
INPUT_SCHEMA = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "title": "propose_architecture input",
    "type": "object",
    "properties": {
        "name": {
            "type": "string",
            "pattern": "^[A-Z][A-Za-z0-9]{2,39}$",
            "description": "Name of the part definition in UpperCamelCase, for example DeliveryInterlock",
        },
        "description": {
            "type": "string",
            "minLength": 1,
            "maxLength": 300,
            "description": "What the part does, one sentence ending with a full stop",
        },
        "requirements": {
            "type": "string",
            "pattern": rf"^\s*{_ID}(\s*,\s*{_ID}){{0,11}}\s*$",
            "maxLength": 500,
            "description": "Identifiers of the requirements that the part satisfies, separated by commas, for "
            "example GPCA-R01, GPCA-R02",
        },
    },
    "required": ["name", "description", "requirements"],
    "additionalProperties": False,
}
_PART = {
    "type": "object",
    "properties": {
        "name": {"type": "string"},
        "usage": {"type": "string"},
        "doc": {"type": "string"},
        "satisfies": {"type": "array", "items": IDENTIFIER},
    },
    "required": ["name", "usage", "doc", "satisfies"],
    "additionalProperties": False,
}
OUTPUT_SCHEMA = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "title": "propose_architecture output",
    "type": "object",
    "properties": {
        "proposed": {"type": "boolean"},
        "part": _PART,
        "errors": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["proposed", "part", "errors"],
    "additionalProperties": False,
}
ASSEMBLED_SCHEMA = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "title": "assembled architecture proposal",
    "type": "object",
    "properties": {
        "requirements": {"type": "array", "items": IDENTIFIER},
        "proposed": {"type": "boolean"},
        "parts": {
            "type": "array",
            "items": {
                **_PART,
                "properties": {"id": IDENTIFIER, **_PART["properties"]},
                "required": ["id", *_PART["required"]],
            },
        },
        "snippet": {"type": "string"},
        "errors": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["requirements", "proposed", "parts", "snippet", "errors"],
    "additionalProperties": False,
}
"""Result of `assemble`: the parts of a turn joined into one proposal (the output of the tool in v1.0.0)."""

_SHORT_NAME = re.compile(r"<'(?P<prefix>[A-Z0-9]+(?:-[A-Z0-9]+)*-ME)(?P<number>\d+)'>")
_INDENT = "    "


def run(repository: GraphRepository, name: str, description: str, requirements: str, *, model: str) -> dict:
    """Check one part against the model; `model` is the text of the SysML v2 model it is added to."""
    satisfies = split_requirements(requirements)
    for requirement in satisfies:
        find(repository, requirement, ("requirement",))  # ToolError for an identifier that is not a requirement
    part = {"name": name, "usage": usage_name(name), "doc": " ".join(description.split()), "satisfies": satisfies}
    result = assemble([part], model)
    return {"proposed": result["proposed"], "part": part, "errors": result["errors"]}


def split_requirements(requirements: str) -> list[str]:
    """The identifiers of a comma-separated string, in order, each once: "GPCA-R01, GPCA-R02" gives two."""
    return list(dict.fromkeys(item.strip() for item in requirements.split(",") if item.strip()))


def assemble(
    parts: Sequence[Mapping[str, Any]],
    model: str,
    requirements: Sequence[str] | None = None,
) -> dict:
    """Join parts (name, doc, satisfies) into one validated proposal, numbered from the model (ASSEMBLED_SCHEMA).

    `requirements` are the requirements of the proposal: each must be satisfied by a part, and no part may
    satisfy another one. Without them, the requirements are those the parts satisfy, in order of first
    appearance. The graph is not read: the requirements of each part were checked by `run`.
    """
    if requirements is None:
        requirements = list(dict.fromkeys(r for part in parts for r in part["satisfies"]))
        errors = []
    else:
        errors = _coverage_errors(requirements, parts)
    usages = requirement_usages(model)
    errors += _name_errors(model, parts)
    wanted = dict.fromkeys(r for r in [*requirements, *(r for part in parts for r in part["satisfies"])])
    errors += [f"{r}: no requirement usage in the model to satisfy" for r in wanted if r not in usages]
    errors += [f"{part['name']}: the description must not contain /* or */" for part in parts if _comment(part)]

    numbers = next_element_ids(model, len(parts))
    proposed = [
        {
            "id": identifier,
            "name": part["name"],
            "usage": usage_name(part["name"]),
            "doc": " ".join(part["doc"].split()),
            "satisfies": list(part["satisfies"]),
        }
        for identifier, part in zip(numbers, parts, strict=True)
    ]
    snippet = ""
    if not errors:
        snippet = render(list(requirements), proposed, usages)
        try:
            parse(insert(model, snippet))
        except ValueError as error:
            errors.append(str(error))
    return {
        "requirements": list(requirements),
        "proposed": not errors,
        "parts": proposed,
        "snippet": snippet,
        "errors": errors,
    }


def bind(model: str):
    """The function of the tool with the text of the model, as `core.tools.call` runs it."""
    return partial(run, model=model)


def parse(text: str):
    """Parse a SysML v2 text with the parser of step D3; raise ValueError on a syntax error."""
    try:
        return sysmlpy.loads(text)
    except sysmlpy.SysMLSyntaxError as error:
        raise ValueError(f"SysML v2 syntax error: {error}") from error


def insert(model: str, snippet: str) -> str:
    """The model with the snippet added at the end of its last package, before the closing brace."""
    body = model.rstrip()
    if not body.endswith("}"):
        raise ValueError("the model does not end with the closing brace of a package")
    return f"{body[:-1].rstrip()}\n\n{snippet}}}\n"


def requirement_usages(model: str) -> dict[str, str]:
    """Identifier of each requirement (GPCA-R01) to the name of its requirement usage in the model (r01)."""
    children = [child for package in parse(model).packages for child in package.children]
    requirements = [child for child in children if type(child).__name__ == "Requirement"]
    definitions = {r.name: r.req_shortname.strip("'") for r in requirements if r._is_definition and r.req_shortname}
    return {
        definitions[r._typed_by_name]: r.name
        for r in requirements
        if not r._is_definition and r.name and r._typed_by_name in definitions
    }


def next_element_ids(model: str, count: int) -> list[str]:
    """The `count` identifiers after the highest model element identifier of the model (GPCA-ME18 gives ME19)."""
    found = list(_SHORT_NAME.finditer(model))
    if not found:
        raise ToolError("no model element identifier in the model to derive a new one from")
    last = max(found, key=lambda match: int(match["number"]))
    width = len(last["number"])
    return [f"{last['prefix']}{int(last['number']) + offset:0{width}d}" for offset in range(1, count + 1)]


def usage_name(name: str) -> str:
    """Name of the part usage of a definition: DeliveryInterlock gives deliveryInterlock."""
    return name[0].lower() + name[1:]


def render(requirements: list[str], parts: list[Mapping[str, Any]], usages: Mapping[str, str]) -> str:
    """The snippet, indented as a member of the package, ending with a new line."""
    lines = [f"// Architecture proposal for {', '.join(requirements)}"]
    for part in parts:
        lines += [
            f"part def <'{part['id']}'> {part['name']} {{",
            f"{_INDENT}doc /* {part['doc']} */",
            "}",
            f"part {part['usage']} : {part['name']};",
        ]
    for requirement in requirements:
        lines += [
            f"satisfy {usages[requirement]} by {part['usage']};" for part in parts if requirement in part["satisfies"]
        ]
    return "".join(f"{_INDENT}{line}\n" for line in lines)


def _coverage_errors(requirements: Sequence[str], parts: Sequence[Mapping[str, Any]]) -> list[str]:
    satisfied = {r for part in parts for r in part["satisfies"]}
    errors = [f"{r}: no proposed part satisfies it" for r in requirements if r not in satisfied]
    errors += [
        f"{part['name']}: satisfies {r}, which is not one of the requirements of the proposal"
        for part in parts
        for r in part["satisfies"]
        if r not in requirements
    ]
    return errors


def _name_errors(model: str, parts: Sequence[Mapping[str, Any]]) -> list[str]:
    taken = {child.name for package in parse(model).packages for child in package.children if child.name}
    errors = []
    seen: set[str] = set()
    for part in parts:
        for name in (part["name"], usage_name(part["name"])):
            if name in taken:
                errors.append(f"{part['name']}: the name {name} is already used in the model")
            elif name in seen:
                errors.append(f"{part['name']}: the name {name} is proposed twice")
            seen.add(name)
    return errors


def _comment(part: Mapping[str, Any]) -> bool:
    return "/*" in part["doc"] or "*/" in part["doc"]
