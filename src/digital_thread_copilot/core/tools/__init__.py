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
from digital_thread_copilot.core.tools import (
    coverage_gaps,
    coverage_matrix,
    draft_test_case,
    impact,
    propose_architecture,
    search,
    test_results,
    trace,
    traceability_report,
)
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
    tool.name: tool for tool in map(Tool.of, (search, trace, impact, test_results, coverage_gaps, coverage_matrix))
}
"""Default tools of the agent: the 5 tools of H1, then `coverage_matrix` (version 2, plan steps A2 and A3)."""


def generation_tools(test_cases_schema: Mapping[str, Any], model: str | None = None) -> dict[str, Tool]:
    """Tools that propose a new artifact or write a report (plan steps H4 and H5).

    `draft_test_case` is bound to the schema of the test case file, `propose_architecture` to the text of the
    SysML v2 model (given only when `model` is given), `traceability_report` reads the graph only. Not in
    `TOOLS`: the default tools of the agent stay the reading tools (the 5 tools of H1 and, in version 2,
    `coverage_matrix`), so the replay recordings of the reading questions stay valid; the generation profile
    of `copilot.proposals` adds these (decision H5-T).
    """
    tools = {
        draft_test_case.NAME: Tool(
            draft_test_case.NAME,
            draft_test_case.DESCRIPTION,
            draft_test_case.INPUT_SCHEMA,
            draft_test_case.OUTPUT_SCHEMA,
            draft_test_case.bind(test_cases_schema),
        ),
        traceability_report.NAME: Tool.of(traceability_report),
    }
    if model is not None:
        tools[propose_architecture.NAME] = Tool(
            propose_architecture.NAME,
            propose_architecture.DESCRIPTION,
            propose_architecture.INPUT_SCHEMA,
            propose_architecture.OUTPUT_SCHEMA,
            propose_architecture.bind(model),
        )
    return tools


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
