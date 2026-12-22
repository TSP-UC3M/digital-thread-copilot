"""The tools on a graph of 1,000 requirements (plan step V3-2): what they keep in memory follows the graph.

The time of a call is not asserted, because it depends on the machine; the number of queries is.
"""

import rdflib
from rdflib.namespace import DCTERMS, RDF

from digital_thread_copilot.core.graph import DTC, THREAD, GraphRepository
from digital_thread_copilot.core.tools import call

SIZE = 1000


def _graph(first: int, last: int) -> rdflib.Graph:
    """Requirement n depends on requirement n - 1; one element satisfies and one test case verifies each."""
    graph = rdflib.Graph()
    for n in range(first, last + 1):
        nodes = {kind: THREAD[f"X-{kind}{n:04d}"] for kind in ("R", "ME", "T")}
        for kind, rdf_class in (("R", DTC.Requirement), ("ME", DTC.PartDefinition), ("T", DTC.TestCase)):
            graph.add((nodes[kind], RDF.type, rdf_class))
            graph.add((nodes[kind], DCTERMS.identifier, rdflib.Literal(f"X-{kind}{n:04d}")))
            graph.add((nodes[kind], DCTERMS.title, rdflib.Literal(f"Title{n}")))
        graph.add((nodes["ME"], DTC.satisfies, nodes["R"]))
        graph.add((nodes["T"], DTC.verifies, nodes["R"]))
        if n > 1:
            graph.add((nodes["R"], DTC.dependsOn, THREAD[f"X-R{n - 1:04d}"]))
    return graph


class CountingRepository(GraphRepository):
    """Counts the queries that reach the graph."""

    queries = 0

    def query(self, sparql, bindings=None):
        self.queries += 1
        return super().query(sparql, bindings)


def test_a_listing_reads_the_artifacts_once_whatever_their_number():
    repository = CountingRepository()
    repository.load(_graph(1, SIZE))
    assert call(repository, "list_artifacts", {"kind": "requirement"})["count"] == SIZE
    assert len(call(repository, "search", {"query": "title", "limit": 50})["results"]) == 50
    assert repository.queries < 10


def test_impact_follows_a_long_chain_and_reads_the_links_once():
    repository = CountingRepository()
    repository.load(_graph(1, SIZE))
    result = call(repository, "impact", {"id": "X-ME0001"})
    assert (len(result["model_elements"]), len(result["requirements"]), len(result["test_cases"])) == (0, SIZE, SIZE)
    before = repository.queries
    assert call(repository, "impact", {"id": f"X-R{SIZE:04d}"})["requirements"] == []
    assert repository.queries == before


def test_a_load_after_a_call_is_seen_by_the_next_call():
    repository = GraphRepository()
    repository.load(_graph(1, 2))
    assert call(repository, "coverage_matrix", {})["totals"]["requirements"] == 2
    assert call(repository, "impact", {"id": "X-R0001"})["test_cases"] == ["X-T0001", "X-T0002"]
    repository.load(_graph(3, 3))
    assert call(repository, "coverage_matrix", {})["totals"]["requirements"] == 3
    assert call(repository, "impact", {"id": "X-R0001"})["test_cases"] == ["X-T0001", "X-T0002", "X-T0003"]
