"""The subgraph returned by the tools of one answer: artifacts and links, as plain data (plan steps H8, H9).

Read from the results of the tool calls of the accepted turn only (`copilot.guardrail.GuardedAnswer`), the turn
whose evidence the guardrail checked: nothing is queried and nothing is inferred, a link is shown only when a tool
returned it. The web chat writes it in clear (`chains`) and draws it (plan step H9). No Chainlit here.

The links keep the direction of the graph (`GPCA-T03 verifies GPCA-R03`); `chains` reads them from model element
to requirement to test case to result, the order of the traceability demonstration.
"""

import re
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from digital_thread_copilot.copilot.agent import NO_SUPPORTING_ARTIFACT
from digital_thread_copilot.copilot.guardrail import GuardedAnswer
from digital_thread_copilot.copilot.ports import ToolCall

KINDS = ("model_element", "requirement", "test_case", "test_result")
"""Kinds of artifact, in the order of the traceability chain."""

AFFECTS = "affects"
"""Link drawn from the changed artifact to each artifact that `impact` returns: the tool gives no path."""

READING = {
    "satisfies": ("satisfies", False),
    "verifies": ("verified by", True),
    "reports-on": ("result", True),
    "depends-on": ("depends on", False),
    AFFECTS: ("affects", False),
}
"""How a link is read in a chain: its words, and whether it is read from its target to its source."""

MAX_PATHS = 200
"""Paths followed at most: a guard for a dense subgraph, far above what one answer returns."""

_KIND_OF_IDENTIFIER = (
    (re.compile(r"-RES$"), "test_result"),
    (re.compile(r"-ME\d+$"), "model_element"),
    (re.compile(r"-T\d+$"), "test_case"),
    (re.compile(r"-R\d+$"), "requirement"),
)


@dataclass(frozen=True)
class Node:
    """An artifact returned by a tool; `status` is the last recorded status of a test result or test case."""

    id: str
    kind: str
    title: str = ""
    status: str = ""


@dataclass(frozen=True)
class Edge:
    """A link returned by a tool, in the direction of the graph: `source relation target`."""

    source: str
    relation: str
    target: str


@dataclass(frozen=True)
class Subgraph:
    """The artifacts and links of one answer; `focus` holds the artifacts the tools were asked about."""

    nodes: tuple[Node, ...]
    edges: tuple[Edge, ...]
    focus: tuple[str, ...]

    def node(self, identifier: str) -> Node:
        return next(node for node in self.nodes if node.id == identifier)


def kind_of(identifier: str) -> str:
    """Kind of an artifact from its identifier, when the tool result does not give it."""
    for pattern, kind in _KIND_OF_IDENTIFIER:
        if pattern.search(identifier):
            return kind
    return "artifact"


class _Builder:
    def __init__(self) -> None:
        self.nodes: dict[str, Node] = {}
        self.edges: dict[Edge, None] = {}
        self.focus: dict[str, None] = {}

    def node(self, identifier: str, kind: str | None = None, title: str = "", status: str = "") -> None:
        known = self.nodes.get(identifier, Node(identifier, kind or kind_of(identifier)))
        self.nodes[identifier] = Node(
            identifier,
            kind or known.kind,
            title or known.title,
            status or known.status,
        )

    def edge(self, source: str, relation: str, target: str) -> None:
        self.edges[Edge(source, relation, target)] = None

    def build(self) -> Subgraph:
        return Subgraph(tuple(self.nodes.values()), tuple(self.edges), tuple(self.focus))


def _trace(graph: _Builder, result: Mapping[str, Any]) -> None:
    artifact = result["artifact"]
    graph.node(artifact["id"], artifact.get("kind"), artifact.get("title", ""))
    for link in result.get("links", ()):
        graph.node(link["id"], link.get("kind"), link.get("title", ""))
        if link["direction"] == "outgoing":
            graph.edge(artifact["id"], link["relation"], link["id"])
        else:
            graph.edge(link["id"], link["relation"], artifact["id"])


def _test_results(graph: _Builder, result: Mapping[str, Any]) -> None:
    artifact = result["artifact"]
    graph.node(artifact["id"], artifact.get("kind"))
    for row in result.get("results", ()):
        test_case, outcome = row["test_case"], row["result"]
        graph.node(test_case, "test_case", row.get("title", ""), "" if outcome else row.get("status", ""))
        for requirement in row.get("verifies", ()):
            graph.node(requirement, "requirement")
            graph.edge(test_case, "verifies", requirement)
        if outcome:
            graph.node(outcome, "test_result", status=row.get("status", ""))
            graph.edge(outcome, "reports-on", test_case)


def _impact(graph: _Builder, result: Mapping[str, Any]) -> None:
    changed = result["changed"]
    graph.node(changed["id"], changed.get("kind"))
    for key, kind in (
        ("model_elements", "model_element"),
        ("requirements", "requirement"),
        ("test_cases", "test_case"),
    ):
        for identifier in result.get(key, ()):
            graph.node(identifier, kind)
            graph.edge(changed["id"], AFFECTS, identifier)


def _coverage_gaps(graph: _Builder, result: Mapping[str, Any]) -> None:
    element = result.get("satisfied_by")
    if element:
        graph.node(element, "model_element")
    for requirement in result.get("requirements", ()):
        graph.node(requirement["id"], "requirement", requirement.get("title", ""))
        if element:
            graph.edge(element, "satisfies", requirement["id"])


def _search(graph: _Builder, result: Mapping[str, Any], cited: frozenset[str]) -> None:
    for hit in result.get("results", ()):
        if hit["id"] in cited:  # a search hit is part of the answer only when the answer cites it
            graph.node(hit["id"], hit.get("kind"), hit.get("title", ""))


_READERS = {"trace": _trace, "test_results": _test_results, "impact": _impact, "coverage_gaps": _coverage_gaps}


def accepted_calls(answer: GuardedAnswer) -> tuple[ToolCall, ...]:
    """Tool calls of the accepted turn; none when the answer is the fixed reply.

    The fixed reply is given by the guardrail after the last rejection, or by the model itself, which the guardrail
    accepts as is (FR-AGT-02, `copilot.guardrail.check`): in both cases no tool result supports the answer.
    """
    if answer.replaced or not answer.turns or answer.text.strip() == NO_SUPPORTING_ARTIFACT:
        return ()
    return answer.turns[-1].tool_calls


def subgraph(answer: GuardedAnswer) -> Subgraph:
    """Artifacts and links returned by the successful tool calls of the accepted turn."""
    graph = _Builder()
    cited = frozenset(answer.cited)
    for call in accepted_calls(answer):
        if call.error is not None or call.result is None:
            continue
        subject = call.arguments.get("id") or call.arguments.get("satisfied_by")
        if isinstance(subject, str):
            graph.focus[subject] = None
        if call.name == "search":
            _search(graph, call.result, cited)
        elif call.name in _READERS:
            _READERS[call.name](graph, call.result)
    return graph.build()


Step = tuple[str, tuple[str, ...]]
"""One step of a chain: the words of the link, then the artifacts it reaches ("" for the first artifact)."""


def _readable(subgraph: Subgraph) -> dict[str, list[tuple[str, str]]]:
    following: dict[str, list[tuple[str, str]]] = {node.id: [] for node in subgraph.nodes}
    for edge in subgraph.edges:
        words, backward = READING.get(edge.relation, (edge.relation, False))
        start, end = (edge.target, edge.source) if backward else (edge.source, edge.target)
        following.setdefault(start, []).append((words, end))
        following.setdefault(end, [])
    return following


def chains(subgraph: Subgraph) -> list[list[Step]]:
    """Every link of the subgraph, in longest paths read in the order of the traceability chain.

    A path starts at an artifact that no link reaches (or, in a cycle, at the first artifact not yet written)
    and stops before an artifact it already holds. A link `affects` (tool `impact`, which gives no path) is only
    the first link of a path and ends it, so that it never reads as a path through other links. A link that no
    path holds (the link that closes a cycle, a link after `affects`) is a chain of its own: every link returned
    by a tool is written once at least. Paths that differ only by their last artifact, reached with the same words,
    are joined in one chain (`GPCA-ME03 depends on GPCA-ME09 satisfies GPCA-R03, GPCA-R06`). An artifact without
    any link is a chain of its own.
    """
    following = _readable(subgraph)
    affects = READING[AFFECTS][0]
    reached = {end for steps in following.values() for words, end in steps if words != affects}
    linked = {start for start, steps in following.items() if steps}
    linked |= {end for steps in following.values() for _, end in steps}
    paths: list[list[tuple[str, str]]] = []
    written: set[str] = set()
    covered: set[tuple[str, str, str]] = set()

    def walk(path: list[tuple[str, str]], seen: frozenset[str]) -> None:
        if len(paths) >= MAX_PATHS:
            return
        first, ended = len(path) == 1, path[-1][0] == affects
        nexts = [
            (words, end)
            for words, end in following[path[-1][1]]
            if end not in seen and not ended and (first or words != affects)
        ]
        if not nexts:
            if len(path) == 1 and path[0][1] in linked:  # reached by `affects` only: written in that chain
                return
            paths.append(path)
            written.update(end for _, end in path)
            covered.update((path[n][1], path[n + 1][0], path[n + 1][1]) for n in range(len(path) - 1))
            return
        for words, end in nexts:
            walk([*path, (words, end)], seen | {end})

    for identifier in [identifier for identifier in following if identifier not in reached]:
        walk([("", identifier)], frozenset({identifier}))
    for identifier in following:  # artifacts reached only inside a cycle
        if identifier not in written:
            walk([("", identifier)], frozenset({identifier}))
    for start, steps in following.items():  # links that no path holds
        for words, end in steps:
            if (start, words, end) not in covered:
                paths.append([("", start), (words, end)])
    return _join_last_links(paths)


def _join_last_links(paths: list[list[tuple[str, str]]]) -> list[list[Step]]:
    joined: list[list[Step]] = []
    by_prefix: dict[tuple[tuple[str, str], ...], list[Step]] = {}
    for path in paths:
        chain: list[Step] = [(words, (end,)) for words, end in path]
        if len(path) >= 2:
            key = (*path[:-1], (path[-1][0], ""))
            if key in by_prefix:
                words, ends = by_prefix[key][-1]
                by_prefix[key][-1] = (words, (*ends, path[-1][1]))
                continue
            by_prefix[key] = chain
        joined.append(chain)
    return joined
