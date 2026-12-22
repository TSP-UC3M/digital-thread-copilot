"""Impact tool (FR-TOOL-03): the artifacts affected, directly or not, when a model element or a requirement changes.

Rules of the reference questions (`eval/questions.yaml`, frozen by the tag eval-questions-v1), applied to the
satisfies, verifies and depends-on links of the graph:

1. A depends-on B: A is affected when B changes, transitively.
2. A changed model element affects the requirements satisfied by itself and by the elements that depend on it,
   then the requirements that depend on those.
3. Affected requirements affect the test cases that verify them.
4. A changed requirement affects the elements that satisfy it and those that satisfy the requirements that
   depend on it.

The changed artifact is returned apart, never in the affected lists. Version 2 (plan step X1): the optional
input `kinds` returns only the affected lists of the kinds a question names, so that an answer about the
affected model elements does not cite the requirements and test cases as well; without it, the three lists are
returned as in v1.0.0.
"""

from collections.abc import Iterable, Mapping

from rdflib.term import Node

from digital_thread_copilot.core.graph import GraphRepository
from digital_thread_copilot.core.tools.artifacts import IDENTIFIER, find, identifiers

NAME = "impact"
DESCRIPTION = (
    "Return the model elements, requirements and test cases affected, directly or indirectly, when a model "
    "element or a requirement changes (transitive depends-on, then satisfies, then verifies). One call takes "
    "one changed element: when several model elements or requirements change, call it once per changed "
    "element, then combine the answers, keeping which change affects which artifact. Ask only for the kinds of "
    'artifact the question names with kinds, for example kinds ["model_element"] when the question asks which '
    "model elements are affected; without kinds, all three lists are returned."
)
AFFECTED = {"model_element": "model_elements", "requirement": "requirements", "test_case": "test_cases"}
"""Kind of artifact named in `kinds` -> list of the output that holds the affected artifacts of that kind."""
INPUT_SCHEMA = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "title": "impact input",
    "type": "object",
    "properties": {
        "id": {**IDENTIFIER, "description": "Identifier of the changed model element or requirement"},
        "kinds": {
            "type": "array",
            "items": {"enum": list(AFFECTED)},
            "minItems": 1,
            "uniqueItems": True,
            "description": "Kinds of affected artifact to return; absent: all three",
        },
    },
    "required": ["id"],
    "additionalProperties": False,
}
_IDS = {"type": "array", "items": IDENTIFIER, "uniqueItems": True}
OUTPUT_SCHEMA = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "title": "impact output",
    "type": "object",
    "properties": {
        "changed": {
            "type": "object",
            "properties": {"id": IDENTIFIER, "kind": {"enum": ["model_element", "requirement"]}},
            "required": ["id", "kind"],
            "additionalProperties": False,
        },
        "model_elements": _IDS,
        "requirements": _IDS,
        "test_cases": _IDS,
    },
    "required": ["changed"],
    "additionalProperties": False,
}
_LINKS = {
    "dependents": "SELECT ?b ?a WHERE { ?a dtc:dependsOn ?b }",
    "satisfied": "SELECT ?e ?r WHERE { ?e dtc:satisfies ?r }",
    "satisfying": "SELECT ?r ?e WHERE { ?e dtc:satisfies ?r }",
    "tests": "SELECT ?r ?t WHERE { ?t dtc:verifies ?r }",
}
"""Links followed by the rules: for each name, a query of pairs (from, to)."""
_OF_KIND = {
    "model_element": "SELECT ?n WHERE { ?n a dtc:PartDefinition }",
    "requirement": "SELECT ?n WHERE { ?n a dtc:Requirement }",
    "test_case": "SELECT ?n WHERE { ?n a dtc:TestCase }",
}


def _links(repository: GraphRepository) -> dict[str, dict[Node, set[Node]]]:
    """The links of `_LINKS`, read once for all the calls: a transitive SPARQL query per call is slow on a large
    graph (plan step V3-2)."""
    links: dict[str, dict[Node, set[Node]]] = {name: {} for name in _LINKS}
    for name, sparql in _LINKS.items():
        for start, end in repository.select(sparql):
            links[name].setdefault(start, set()).add(end)
    return links


def _nodes(repository: GraphRepository) -> dict[str, set[Node]]:
    return {kind: {node for (node,) in repository.select(sparql)} for kind, sparql in _OF_KIND.items()}


def _step(nodes: Iterable[Node], links: Mapping[Node, set[Node]]) -> set[Node]:
    """Nodes reached from `nodes` by one link."""
    return {end for node in nodes for end in links.get(node, ())}


def _closure(nodes: Iterable[Node], links: Mapping[Node, set[Node]]) -> set[Node]:
    """`nodes` and every node reached from them by any number of links."""
    reached = set(nodes)
    new = reached
    while new:
        new = _step(new, links) - reached
        reached |= new
    return reached


def run(repository: GraphRepository, id: str, kinds: list[str] | None = None) -> dict:
    changed = find(repository, id, ("model_element", "requirement"))
    links = repository.view(_links)
    dependents = _closure({changed.node}, links["dependents"])  # rule 1
    affected = {}
    if changed.kind == "model_element":
        affected["model_element"] = dependents
        affected["requirement"] = _closure(_step(dependents, links["satisfied"]), links["dependents"])  # rule 2
    else:
        affected["model_element"] = _step(dependents, links["satisfying"])  # rule 4
        affected["requirement"] = dependents
    affected["test_case"] = _step(affected["requirement"], links["tests"])  # rule 3
    of_kind, names = repository.view(_nodes), identifiers(repository)
    wanted = set(AFFECTED) if kinds is None else set(kinds)
    result: dict = {"changed": {"id": changed.id, "kind": changed.kind}}
    for kind, name in AFFECTED.items():
        if kind in wanted:
            found = {names[node] for node in affected[kind] & of_kind[kind] if node in names}
            result[name] = sorted(found - {changed.id})
    return result
