"""Propose architecture tool (plan step H5, FR-GEN-02).

Drafts a SysML v2 snippet that proposes an architecture for one or several requirements: one part definition
and one part per proposed component, and one `satisfy` per requirement and component that satisfies it. The
model names and describes the parts from the requirement texts it read with the other tools; the tool writes
the SysML, gives each part definition the next free short name of the model (highest GPCA-ME number + 1) and
validates the snippet before it is proposed: every requirement is a requirement of the graph and is satisfied
by at least one part, no name clashes with the model, and the model with the snippet parses with 0 error with
the SysML v2 parser of step D3 (sysmlpy). An invalid draft is not proposed: the result carries the errors, so
that the agent can correct it.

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
    "Propose an architecture for one or several requirements as a SysML v2 snippet: give the requirement "
    "identifiers and the parts you propose, each with a name, a one-sentence description and the requirements "
    "it satisfies, written from the requirement texts returned by the tools. The tool writes the snippet, "
    "names the parts GPCA-ME<n> and checks that it parses and that every requirement is satisfied. Nothing is "
    "written: an accepted proposal is shown to the engineer for confirmation."
)
_PART = {
    "type": "object",
    "properties": {
        "name": {
            "type": "string",
            "pattern": "^[A-Z][A-Za-z0-9]{2,39}$",
            "description": "Name of the part definition in UpperCamelCase, for example DeliveryInterlock",
        },
        "doc": {
            "type": "string",
            "minLength": 1,
            "maxLength": 300,
            "description": "What the part does, one sentence ending with a full stop",
        },
        "satisfies": {
            "type": "array",
            "items": IDENTIFIER,
            "minItems": 1,
            "uniqueItems": True,
            "description": "Identifiers of the requirements that the part satisfies",
        },
    },
    "required": ["name", "doc", "satisfies"],
    "additionalProperties": False,
}
INPUT_SCHEMA = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "title": "propose_architecture input",
    "type": "object",
    "properties": {
        "requirements": {
            "type": "array",
            "items": IDENTIFIER,
            "minItems": 1,
            "maxItems": 12,
            "uniqueItems": True,
            "description": "Identifiers of the requirements of the proposal, for example GPCA-R01",
        },
        "parts": {"type": "array", "items": _PART, "minItems": 1, "maxItems": 8},
    },
    "required": ["requirements", "parts"],
    "additionalProperties": False,
}
OUTPUT_SCHEMA = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "title": "propose_architecture output",
    "type": "object",
    "properties": {
        "requirements": {"type": "array", "items": IDENTIFIER},
        "proposed": {"type": "boolean"},
        "parts": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "id": IDENTIFIER,
                    "name": {"type": "string"},
                    "usage": {"type": "string"},
                    "doc": {"type": "string"},
                    "satisfies": {"type": "array", "items": IDENTIFIER},
                },
                "required": ["id", "name", "usage", "doc", "satisfies"],
                "additionalProperties": False,
            },
        },
        "snippet": {"type": "string"},
        "errors": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["requirements", "proposed", "parts", "snippet", "errors"],
    "additionalProperties": False,
}

_SHORT_NAME = re.compile(r"<'(?P<prefix>[A-Z0-9]+(?:-[A-Z0-9]+)*-ME)(?P<number>\d+)'>")
_INDENT = "    "


def run(
    repository: GraphRepository,
    requirements: Sequence[str],
    parts: Sequence[Mapping[str, Any]],
    *,
    model: str,
) -> dict:
    """Draft and validate the snippet; `model` is the text of the SysML v2 model it is added to."""
    for requirement in requirements:
        find(repository, requirement, ("requirement",))  # ToolError for an identifier that is not a requirement
    usages = requirement_usages(model)
    errors = _coverage_errors(requirements, parts) + _name_errors(model, parts)
    errors += [f"{r}: no requirement usage in the model to satisfy" for r in requirements if r not in usages]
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
