"""Graph repository of the digital thread (ADR-0003; Repository pattern of ADR-0017).

The only code that holds the rdflib graph and runs SPARQL: the other packages read and change the
digital thread through this object.
"""

from collections.abc import Callable, Mapping
from typing import Any, TypeVar

import rdflib
from rdflib.namespace import DCTERMS, RDF
from rdflib.plugins.sparql import prepareQuery
from rdflib.plugins.sparql.sparql import Query
from rdflib.term import Node

DTC = rdflib.Namespace("https://tsp-uc3m.github.io/digital-thread-copilot/ontology#")
THREAD = rdflib.Namespace("https://tsp-uc3m.github.io/digital-thread-copilot/gpca/")
"""Namespace of the artifacts of every case study (plan step V3-2); each one is told apart by its identifier.

The address keeps the name of the first case study, and so does its prefix `gpca` in the queries: the competency
questions, the description of the tool `query_graph` and the replay recordings are written with them.
"""
OSLC_QM = rdflib.Namespace("http://open-services.net/ns/qm#")

_View = TypeVar("_View")


class GraphRepository:
    """In-memory digital thread: load triples, count instances, run SPARQL SELECT queries."""

    def __init__(self) -> None:
        self._graph = rdflib.Graph()
        for prefix, namespace in (("dtc", DTC), ("gpca", THREAD), ("dcterms", DCTERMS), ("oslc_qm", OSLC_QM)):
            self._graph.bind(prefix, namespace)
        self._prepared: dict[str, Query] = {}
        self._views: dict[Callable[..., Any], Any] = {}

    def __len__(self) -> int:
        return len(self._graph)

    def load(self, graph: rdflib.Graph) -> int:
        """Add the triples of `graph` and return the number of triples that were new."""
        self._views.clear()
        before = len(self._graph)
        self._graph += graph
        return len(self._graph) - before

    def count(self, rdf_class: rdflib.URIRef) -> int:
        """Number of distinct nodes typed with `rdf_class` (no inference)."""
        return len(set(self._graph.subjects(RDF.type, rdf_class)))

    def query(self, sparql: str, bindings: Mapping[str, Node] | None = None) -> list[tuple[Node, ...]]:
        """Run a SPARQL SELECT query, with optional initial bindings, and return its rows."""
        result = self._graph.query(sparql, initBindings=dict(bindings or {}))
        return [tuple(row) for row in result]

    def select(self, sparql: str, bindings: Mapping[str, Node] | None = None) -> list[tuple[Node, ...]]:
        """`query` for the fixed queries of the tools: each text is parsed once, then kept (plan step V3-2)."""
        if sparql not in self._prepared:
            self._prepared[sparql] = prepareQuery(sparql, initNs=dict(self._graph.namespaces()))
        return self.query(self._prepared[sparql], bindings)  # type: ignore[arg-type]

    def view(self, build: "Callable[[GraphRepository], _View]") -> _View:
        """What `build` reads from the whole graph, computed once and kept until the next `load`.

        The same object is returned to every caller, which must not change it.
        """
        if build not in self._views:
            self._views[build] = build(self)
        return self._views[build]

    def snapshot(self) -> rdflib.Graph:
        """Copy of the current graph, for validation before a load."""
        copy = rdflib.Graph()
        copy += self._graph
        return copy
