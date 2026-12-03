"""Deterministic tools of the copilot (plan step H1, FR-TOOL-01 to FR-TOOL-05; ADR-0002, ADR-0017).

Each tool is a function of the graph repository with a JSON Schema for its input and one for its output. The
agent reads the digital thread only through `call`, which checks the arguments against the input schema,
runs the tool and checks the result against the output schema. Tools only read the graph; no language model.
"""

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from types import ModuleType
from typing import Any

import jsonschema

from digital_thread_copilot.core.graph import GraphRepository
from digital_thread_copilot.core.tools import coverage_gaps, draft_test_case, impact, search, test_results, trace
from digital_thread_copilot.core.tools.artifacts import ToolError

__all__ = ["TOOLS", "Tool", "ToolError", "call", "generation_tools", "schemas"]


@dataclass(frozen=True)
class Tool:
    """A tool as the agent sees it: name, description, input and output schemas, and the function."""

    name: str
    description: str
    input_schema: Mapping[str, Any]
    output_schema: Mapping[str, Any]
    function: Callable[..., dict]

    @classmethod
    def of(cls, module: ModuleType) -> "Tool":
        return cls(module.NAME, module.DESCRIPTION, module.INPUT_SCHEMA, module.OUTPUT_SCHEMA, module.run)


TOOLS: dict[str, Tool] = {
    tool.name: tool for tool in map(Tool.of, (search, trace, impact, test_results, coverage_gaps))
}


def generation_tools(test_cases_schema: Mapping[str, Any]) -> dict[str, Tool]:
    """Tools that propose a new artifact (plan step H4), bound to the schema of the test case file.

    Not in `TOOLS` yet: they reach the agent with the confirmed write of `copilot.commands` (plan step H3),
    which also changes the tools the model sees and so needs new replay recordings.
    """
    module = draft_test_case
    return {
        module.NAME: Tool(
            module.NAME, module.DESCRIPTION, module.INPUT_SCHEMA, module.OUTPUT_SCHEMA, module.bind(test_cases_schema)
        )
    }


def call(
    repository: GraphRepository, name: str, arguments: Mapping[str, Any], tools: Mapping[str, Tool] = TOOLS
) -> dict:
    """Run the tool `name` of `tools` with `arguments` (a JSON object); raise ToolError on a bad call."""
    if name not in tools:
        raise ToolError(f"unknown tool {name!r}; tools: {', '.join(tools)}")
    tool = tools[name]
    if not isinstance(arguments, Mapping):
        raise ToolError(f"{name}: the arguments must be a JSON object, not {type(arguments).__name__}")
    try:
        jsonschema.validate(dict(arguments), tool.input_schema)
    except jsonschema.ValidationError as error:
        raise ToolError(f"{name}: invalid arguments at {list(error.absolute_path)}: {error.message}") from error
    result = tool.function(repository, **arguments)
    jsonschema.validate(result, tool.output_schema)  # a failure here is a bug of the tool, not of the call
    return result


def schemas() -> dict[str, dict[str, Any]]:
    """Description and schemas of every tool, in the form an agent framework registers them."""
    return {
        tool.name: {"description": tool.description, "input": tool.input_schema, "output": tool.output_schema}
        for tool in TOOLS.values()
    }
