"""Unit tests of the deterministic tools on a small hand-made graph (plan step H1, FR-TOOL-01 to FR-TOOL-05).

The graph has what the case study lacks: a dependency cycle, a passed and a failed result, a test case with no
recorded result, a requirement that depends on a model element and a node of a kind the tools do not know.
It is built in memory, without the ingestion pipeline, so these tests run in milliseconds.
"""

import jsonschema
import pytest
import rdflib
from rdflib.namespace import DCTERMS, RDF

from digital_thread_copilot.core.graph import DTC, OSLC_QM, THREAD, GraphRepository
from digital_thread_copilot.core.tools import TOOLS, ToolError, call, schemas

ARTIFACTS = {
    "X-R1": (DTC.Requirement, "FlowStopsWhenOff", "While the pump is off, the flow shall stop."),
    "X-R2": (DTC.Requirement, "AlarmOnOcclusion", "When the line is occluded, the pump shall raise an alarm."),
    "X-R3": (DTC.Requirement, "DisplayRate", "The pump shall display the flow rate."),
    "X-M1": (DTC.PartDefinition, "PumpMotor", "Drives the flow."),
    "X-M2": (DTC.PartDefinition, "RateDisplay", "Shows the rate."),
    "X-M3": (DTC.PartDefinition, "DisplayDriver", "Drives the display."),
    "X-T1": (DTC.TestCase, "Flow stops when off", "Given: on. When: off. Then: no flow."),
    "X-T2": (DTC.TestCase, "Alarm on occlusion", "Given: running. When: occlusion. Then: alarm."),
    "X-T3": (DTC.TestCase, "Alarm stays on", "Given: alarm. When: wait. Then: alarm."),
    "X-P1": (rdflib.URIRef("https://example.org/Port"), "MotorPort", "Port of the motor, flow output."),
}
LINKS = [
    ("X-M1", DTC.satisfies, "X-R1"),
    ("X-M2", DTC.satisfies, "X-R3"),
    ("X-M2", DTC.dependsOn, "X-M1"),
    ("X-M2", DTC.dependsOn, "X-M3"),
    ("X-M3", DTC.dependsOn, "X-M2"),  # cycle
    ("X-R2", DTC.dependsOn, "X-R1"),
    ("X-R3", DTC.dependsOn, "X-M3"),  # a requirement depending on an element: never an affected element
    ("X-M1", DTC.dependsOn, "X-P1"),  # a node of an unknown kind: ignored by every tool
    ("X-T1", DTC.verifies, "X-R1"),
    ("X-T2", DTC.verifies, "X-R2"),
    ("X-T3", DTC.verifies, "X-R2"),
]
RESULTS = {"X-T1": "passed", "X-T2": "failed"}  # X-T3 has no recorded result


@pytest.fixture(scope="module")
def repository() -> GraphRepository:
    graph = rdflib.Graph()
    for identifier, (rdf_type, title, text) in ARTIFACTS.items():
        node = THREAD[identifier]
        graph += [
            (node, RDF.type, rdf_type),
            (node, DCTERMS.identifier, rdflib.Literal(identifier)),
            (node, DCTERMS.title, rdflib.Literal(title)),
            (node, DCTERMS.description, rdflib.Literal(text)),
        ]
    graph += [(THREAD[source], predicate, THREAD[target]) for source, predicate, target in LINKS]
    for test_case, status in RESULTS.items():
        node = THREAD[f"{test_case}-RES"]
        graph += [
            (node, RDF.type, DTC.TestResult),
            (node, DCTERMS.identifier, rdflib.Literal(f"{test_case}-RES")),
            (node, DTC.reportsOn, THREAD[test_case]),
            (node, OSLC_QM.status, rdflib.Literal(status)),
        ]
    repository = GraphRepository()
    repository.load(graph)
    return repository


@pytest.mark.req("FR-TOOL-01")
def test_search_counts_the_query_words_found_in_split_titles_and_texts(repository):
    results = call(repository, "search", {"query": "occlusion alarms"})["results"]
    assert [(result["id"], result["score"]) for result in results] == [("X-R2", 2)]


@pytest.mark.req("FR-TOOL-01")
def test_search_ignores_common_words(repository):
    assert call(repository, "search", {"query": "which of the"})["results"] == []


@pytest.mark.req("FR-TOOL-01")
def test_search_by_kind_with_a_limit_and_a_named_identifier_first(repository):
    results = call(repository, "search", {"query": "X-T3 alarm", "kind": "any", "limit": 2})["results"]
    assert [result["id"] for result in results] == ["X-T3", "X-R2"]
    flow = call(repository, "search", {"query": "flow", "kind": "model_element"})["results"]
    assert [result["id"] for result in flow] == ["X-M1"]


@pytest.mark.req("FR-TOOL-02")
def test_trace_returns_the_direct_links_in_both_directions(repository):
    links = call(repository, "trace", {"id": "X-M2"})["links"]
    assert [(link["relation"], link["direction"], link["id"]) for link in links] == [
        ("depends-on", "incoming", "X-M3"),
        ("depends-on", "outgoing", "X-M1"),
        ("depends-on", "outgoing", "X-M3"),
        ("satisfies", "outgoing", "X-R3"),
    ]


@pytest.mark.req("FR-TOOL-02")
def test_trace_of_a_test_case_includes_its_result(repository):
    result = call(repository, "trace", {"id": "X-T1"})
    assert result["artifact"] == {
        "id": "X-T1",
        "kind": "test_case",
        "title": "Flow stops when off",
        "text": "Given: on. When: off. Then: no flow.",
    }
    assert [(link["relation"], link["direction"], link["id"]) for link in result["links"]] == [
        ("reports-on", "incoming", "X-T1-RES"),
        ("verifies", "outgoing", "X-R1"),
    ]


@pytest.mark.req("FR-TOOL-01", "FR-TOOL-02")
def test_nodes_of_an_unknown_kind_are_ignored(repository):
    assert call(repository, "search", {"query": "motor port", "kind": "any"})["results"][0]["id"] == "X-M1"
    found = call(repository, "search", {"query": "port", "kind": "any"})["results"]
    assert "X-P1" not in [result["id"] for result in found]
    assert [link["id"] for link in call(repository, "trace", {"id": "X-M1"})["links"]] == ["X-M2", "X-R1"]


@pytest.mark.req("FR-TOOL-02")
def test_trace_of_an_unknown_identifier_is_an_error(repository):
    with pytest.raises(ToolError, match="no artifact with identifier 'X-R9'"):
        call(repository, "trace", {"id": "X-R9"})


@pytest.mark.req("FR-TOOL-03")
def test_impact_of_a_model_element_is_transitive_and_survives_a_cycle(repository):
    assert call(repository, "impact", {"id": "X-M1"}) == {
        "changed": {"id": "X-M1", "kind": "model_element"},
        "model_elements": ["X-M2", "X-M3"],
        "requirements": ["X-R1", "X-R2", "X-R3"],
        "test_cases": ["X-T1", "X-T2", "X-T3"],
    }
    # X-M3 depends on X-M2, which depends on X-M3: the changed element is never in its own impact.
    assert call(repository, "impact", {"id": "X-M3"})["model_elements"] == ["X-M2"]


@pytest.mark.req("FR-TOOL-03")
def test_impact_of_a_requirement_reaches_its_dependents_and_their_tests(repository):
    assert call(repository, "impact", {"id": "X-R1"}) == {
        "changed": {"id": "X-R1", "kind": "requirement"},
        "model_elements": ["X-M1"],
        "requirements": ["X-R2"],
        "test_cases": ["X-T1", "X-T2", "X-T3"],
    }


@pytest.mark.req("FR-TOOL-03")
def test_impact_of_a_test_case_is_refused(repository):
    with pytest.raises(ToolError, match="X-T1 is a test_case"):
        call(repository, "impact", {"id": "X-T1"})


@pytest.mark.req("FR-TOOL-04")
def test_results_keep_the_recorded_status_or_say_there_is_none(repository):
    results = call(repository, "test_results", {"id": "X-R2"})["results"]
    assert [(entry["test_case"], entry["result"], entry["status"]) for entry in results] == [
        ("X-T2", "X-T2-RES", "failed"),
        ("X-T3", None, "no-result"),
    ]


@pytest.mark.req("FR-TOOL-04")
def test_results_of_a_model_element_and_of_a_test_result(repository):
    [entry] = call(repository, "test_results", {"id": "X-M1"})["results"]
    assert (entry["test_case"], entry["status"], entry["verifies"]) == ("X-T1", "passed", ["X-R1"])
    [entry] = call(repository, "test_results", {"id": "X-T1-RES"})["results"]
    assert entry["test_case"] == "X-T1"


@pytest.mark.req("FR-TOOL-04")
def test_results_of_an_artifact_without_linked_test_are_empty(repository):
    assert call(repository, "test_results", {"id": "X-M3"})["results"] == []


@pytest.mark.req("FR-TOOL-05")
def test_coverage_gaps_returns_the_requirements_without_test(repository):
    assert call(repository, "coverage_gaps", {}) == {
        "satisfied_by": None,
        "requirements": [{"id": "X-R3", "title": "DisplayRate"}],
    }


@pytest.mark.req("FR-TOOL-05")
def test_coverage_gaps_of_a_model_element(repository):
    assert call(repository, "coverage_gaps", {"satisfied_by": "X-M2"})["requirements"] == [
        {"id": "X-R3", "title": "DisplayRate"}
    ]
    assert call(repository, "coverage_gaps", {"satisfied_by": "X-M1"})["requirements"] == []
    assert call(repository, "coverage_gaps", {"satisfied_by": None})["requirements"] == [
        {"id": "X-R3", "title": "DisplayRate"}
    ]


@pytest.mark.req("FR-TOOL-05")
def test_coverage_gaps_needs_a_model_element(repository):
    with pytest.raises(ToolError, match="X-R1 is a requirement; expected: model_element"):
        call(repository, "coverage_gaps", {"satisfied_by": "X-R1"})


@pytest.mark.parametrize(
    ("name", "arguments", "message"),
    [
        ("delete", {}, "unknown tool 'delete'"),
        ("trace", {}, "'id' is a required property"),
        ("trace", {"id": "X-R1", "depth": 2}, "Additional properties are not allowed"),
        ("impact", {"id": "x-r1; DROP"}, "does not match"),
        ("search", {"query": "alarm", "limit": 0}, "less than the minimum"),
        ("trace", ["X-R1"], "must be a JSON object, not list"),
    ],
)
def test_a_call_with_invalid_arguments_is_an_error(repository, name, arguments, message):
    with pytest.raises(ToolError, match=message):
        call(repository, name, arguments)


def test_every_tool_declares_valid_json_schemas():
    assert list(TOOLS) == [
        "search",
        "trace",
        "impact",
        "test_results",
        "coverage_gaps",
        "coverage_matrix",
        "list_artifacts",
        "query_graph",
    ]
    for name, entry in schemas().items():
        assert entry["description"], name
        for schema in (entry["input"], entry["output"]):
            jsonschema.Draft202012Validator.check_schema(schema)
            assert schema["type"] == "object"
