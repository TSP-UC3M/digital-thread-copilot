"""Adapter of the requirements YAML (ADR-0005) to RDF, for the ingestion pipeline (plan step G1).

The file is checked against its JSON Schema before mapping; each requirement becomes a node
`dtc:Requirement` with its identifier, name, text and source in Dublin Core terms.
"""

import json
from pathlib import Path

import jsonschema
import rdflib
import yaml
from rdflib.namespace import DCTERMS, RDF

from digital_thread_copilot.core.graph import DTC, THREAD


class RequirementsAdapter:
    """Reads `requirements.yaml`; raises ValueError on malformed YAML or a schema violation."""

    name = "requirements"

    def __init__(self, schema_path: Path) -> None:
        self._schema = json.loads(schema_path.read_text(encoding="utf-8"))

    def read(self, path: Path) -> rdflib.Graph:
        try:
            document = yaml.safe_load(path.read_text(encoding="utf-8"))
        except yaml.YAMLError as error:
            raise ValueError(f"malformed YAML: {error}") from error
        try:
            jsonschema.validate(document, self._schema)
        except jsonschema.ValidationError as error:
            raise ValueError(f"schema violation at {list(error.absolute_path)}: {error.message}") from error
        graph = rdflib.Graph()
        for item in document["requirements"]:
            node = THREAD[item["id"]]
            graph.add((node, RDF.type, DTC.Requirement))
            graph.add((node, DCTERMS.identifier, rdflib.Literal(item["id"])))
            graph.add((node, DCTERMS.title, rdflib.Literal(item["name"])))
            graph.add((node, DCTERMS.description, rdflib.Literal(item["text"])))
            graph.add((node, DCTERMS.source, rdflib.Literal(source_text(item["source"]))))
        return graph


def source_text(source: dict) -> str:
    """'S1, section 4.1.2.1, REQ 6', the form of the example graph of E1."""
    return ", ".join([source["document"], f"section {source['section']}", *source["identifiers"]])
