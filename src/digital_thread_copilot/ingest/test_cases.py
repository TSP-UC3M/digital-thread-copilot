"""Adapters of the case study test cases (YAML) and of their recorded results (JUnit XML), plan step G3.

Test cases: the YAML is checked against its JSON Schema (ADR-0005, ADR-0006), then each test case becomes a
`dtc:TestCase` node linked by `dtc:verifies` to the requirements it verifies.

Results: each `<testcase>` of the JUnit XML becomes a `dtc:TestResult` node `<test case>-RES` that reports on
its test case, with the OSLC status passed, failed or not-run. A test skipped in JUnit XML (decision D4-RES:
no executable model) is ingested as not-run with its reason, "Skipped in JUnit XML: <message>" (decision
G3-SKIP), never as passed or failed.
"""

import json
import xml.etree.ElementTree as ElementTree
from pathlib import Path

import jsonschema
import rdflib
import yaml
from rdflib.namespace import DCTERMS, RDF

from digital_thread_copilot.core.graph import DTC, GPCA

OSLC_QM = rdflib.Namespace("http://open-services.net/ns/qm#")
SKIPPED_PREFIX = "Skipped in JUnit XML: "


class TestCasesAdapter:
    """Reads `test-cases.yaml`; raises ValueError on malformed YAML or a schema violation."""

    __test__ = False  # not a pytest test class, despite its name
    name = "test-cases"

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
        for item in document["test_cases"]:
            node = GPCA[item["id"]]
            graph.add((node, RDF.type, DTC.TestCase))
            graph.add((node, DCTERMS.identifier, rdflib.Literal(item["id"])))
            graph.add((node, DCTERMS.title, rdflib.Literal(item["title"])))
            steps = f"Given: {item['given']} When: {item['when']} Then: {item['then']}"
            graph.add((node, DCTERMS.description, rdflib.Literal(steps)))
            for requirement in item["verifies"]:
                graph.add((node, DTC.verifies, GPCA[requirement]))
        return graph


class JUnitResultsAdapter:
    """Reads a JUnit XML file of recorded results; raises ValueError on malformed XML."""

    name = "junit-results"

    def read(self, path: Path) -> rdflib.Graph:
        try:
            root = ElementTree.parse(path).getroot()
        except ElementTree.ParseError as error:
            raise ValueError(f"malformed XML: {error}") from error
        graph = rdflib.Graph()
        for case in root.iter("testcase"):
            test_case = case.get("name")
            if not test_case:
                raise ValueError("a <testcase> has no name")
            status, reason = outcome(case)
            node = GPCA[f"{test_case}-RES"]
            graph.add((node, RDF.type, DTC.TestResult))
            graph.add((node, DCTERMS.identifier, rdflib.Literal(f"{test_case}-RES")))
            graph.add((node, DTC.reportsOn, GPCA[test_case]))
            graph.add((node, OSLC_QM.status, rdflib.Literal(status)))
            if reason is not None:
                graph.add((node, DCTERMS.description, rdflib.Literal(reason)))
        return graph


def outcome(case: ElementTree.Element) -> tuple[str, str | None]:
    """OSLC status of a JUnit test case, and the reason of a skipped one."""
    if case.find("failure") is not None or case.find("error") is not None:
        return "failed", None
    skipped = case.find("skipped")
    if skipped is not None:
        return "not-run", SKIPPED_PREFIX + (skipped.get("message") or "no reason given")
    return "passed", None
