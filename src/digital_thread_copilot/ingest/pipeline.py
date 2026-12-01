"""Ingestion pipeline: read and map each artifact to RDF, validate with SHACL, load (ADR-0017).

Validation runs on the graph as it would be after the load, without inference (ADR-0003). Nothing is
loaded if one artifact cannot be read or if the result violates a shape.
"""

from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path

import pyshacl
import rdflib

from digital_thread_copilot.core.graph import GraphRepository
from digital_thread_copilot.core.ports import ArtifactAdapter


class IngestError(Exception):
    """An artifact cannot be read, or the resulting graph violates the shapes."""


@dataclass(frozen=True)
class Source:
    """One artifact file and the adapter of its format."""

    adapter: ArtifactAdapter
    path: Path


def read(sources: Iterable[Source]) -> rdflib.Graph:
    """Filter 1: read and map every source to RDF, in one staged graph."""
    staged = rdflib.Graph()
    for source in sources:
        try:
            staged += source.adapter.read(source.path)
        except (OSError, ValueError) as error:
            raise IngestError(f"{source.adapter.name}: cannot read {source.path}: {error}") from error
    return staged


def validate(graph: rdflib.Graph, shapes: rdflib.Graph, ontology: rdflib.Graph | None = None) -> None:
    """Filter 2: check `graph` against the SHACL `shapes`, without inference.

    With `ontology`, its `rdfs:subClassOf` axioms let a class target reach the subclasses (a part definition
    is a model element), as the shapes of E2 expect; no triple is inferred.
    """
    conforms, _, report = pyshacl.validate(graph, shacl_graph=shapes, ont_graph=ontology, inference="none")
    if not conforms:
        raise IngestError(f"SHACL validation failed:\n{report}")


def ingest(
    sources: Iterable[Source],
    repository: GraphRepository,
    shapes: rdflib.Graph | None = None,
    ontology: rdflib.Graph | None = None,
) -> int:
    """Read, validate and load `sources` into `repository`; return the number of new triples."""
    staged = read(sources)
    if shapes is not None:
        candidate = repository.snapshot()
        candidate += staged
        validate(candidate, shapes, ontology)
    return repository.load(staged)
