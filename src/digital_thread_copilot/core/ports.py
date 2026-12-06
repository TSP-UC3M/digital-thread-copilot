"""Ports of the core, as Python protocols (hexagonal architecture, ADR-0017)."""

from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Protocol

import rdflib


class ArtifactAdapter(Protocol):
    """Reads one artifact format and maps it to RDF (Adapter pattern); one adapter per format."""

    name: str

    def read(self, path: Path) -> rdflib.Graph:
        """Return the triples of the artifact at `path`; raise ValueError on malformed input."""


class TestExecutor(Protocol):
    """Runs test cases of the digital thread and returns their computed results (FR-TOOL-04, decision T7-A).

    The adapter is wired by the composition root; the core never imports the system under test.
    """

    __test__ = False  # not a test class for pytest
    name: str

    def execute(self, test_cases: Sequence[str]) -> Mapping[str, tuple[str, str]]:
        """Status (passed, failed or not-run) and reason of each test case, by identifier."""
