"""Lookups shared by the tools: an artifact of the graph by its identifier, its kind, title and text.

Every tool names artifacts by their `dcterms:identifier` (GPCA-R01, GPCA-ME02, GPCA-T01, GPCA-T01-RES), never
by IRI, so that each identifier of a tool result can be cited in an answer and checked by the guardrail.
"""

from dataclasses import dataclass

import rdflib
from rdflib.term import Node

from digital_thread_copilot.core.graph import DTC, GraphRepository

KINDS = {
    DTC.Requirement: "requirement",
    DTC.PartDefinition: "model_element",
    DTC.TestCase: "test_case",
    DTC.TestResult: "test_result",
}
IDENTIFIER = {"type": "string", "pattern": "^[A-Z][A-Z0-9]*(-[A-Z0-9]+)+$", "maxLength": 40}
KIND = {"enum": sorted(KINDS.values())}
_LOOKUP = """
SELECT ?node ?type ?title ?text WHERE {
    ?node dcterms:identifier ?id ; a ?type .
    OPTIONAL { ?node dcterms:title ?title }
    OPTIONAL { ?node dcterms:description ?text }
}"""
_IDENTIFIERS = "SELECT ?node ?id WHERE { ?node dcterms:identifier ?id }"


class ToolError(Exception):
    """A tool cannot answer: unknown identifier, wrong kind of artifact or invalid arguments."""


@dataclass(frozen=True)
class Artifact:
    """One artifact of the digital thread, as the tools return it."""

    node: Node
    id: str
    kind: str
    title: str
    text: str

    def summary(self) -> dict:
        return {"id": self.id, "kind": self.kind, "title": self.title, "text": self.text}


def find(repository: GraphRepository, identifier: str, kinds: tuple[str, ...] | None = None) -> Artifact:
    """The artifact with `identifier`; raise ToolError if there is none or if its kind is not in `kinds`."""
    for node, rdf_type, title, text in repository.query(_LOOKUP, {"id": rdflib.Literal(identifier)}):
        if rdf_type in KINDS:
            artifact = Artifact(node, identifier, KINDS[rdf_type], str(title or ""), str(text or ""))
            if kinds is not None and artifact.kind not in kinds:
                raise ToolError(f"{identifier} is a {artifact.kind}; expected: {', '.join(kinds)}")
            return artifact
    raise ToolError(f"no artifact with identifier {identifier!r} in the graph")


def identifiers(repository: GraphRepository) -> dict[Node, str]:
    """Identifier of every node that has one."""
    return {node: str(value) for node, value in repository.query(_IDENTIFIERS)}


def ids_of(repository: GraphRepository, sparql: str, bindings: dict[str, Node]) -> list[str]:
    """Sorted identifiers of the nodes bound to the first variable of `sparql`."""
    names = identifiers(repository)
    return sorted({names[row[0]] for row in repository.query(sparql, bindings) if row[0] in names})
