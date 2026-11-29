"""Ports of the core, as Python protocols (hexagonal architecture, ADR-0017)."""

from pathlib import Path
from typing import Protocol

import rdflib


class ArtifactAdapter(Protocol):
    """Reads one artifact format and maps it to RDF (Adapter pattern); one adapter per format."""

    name: str

    def read(self, path: Path) -> rdflib.Graph:
        """Return the triples of the artifact at `path`; raise ValueError on malformed input."""
