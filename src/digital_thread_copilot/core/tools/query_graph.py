"""Graph query tool (plan step X3 of version 2): one read-only SPARQL SELECT query on the digital thread.

A last resort for questions that no other tool answers. The query is parsed before it runs and refused unless it is
one SELECT query that reads the graph in memory only: no update (INSERT, DELETE, LOAD, CLEAR...), no SERVICE
(federated query), no FROM or FROM NAMED (they would load another graph), no BASE, and only the fixed prefixes of
the ontology (a PREFIX line may repeat one of them, never declare another). At most `ROW_LIMIT` rows are returned,
and a query still running after `TIMEOUT` seconds is stopped. Every refusal and every failure is a ToolError whose
message the model can read and act on. Not in `TOOLS`: registering it changes the replay fingerprints (plan of
version 2, step X7 registers it).
"""

import ctypes
import threading

import rdflib
from pyparsing import ParseResults
from rdflib.namespace import DCTERMS, OWL, RDF, RDFS, XSD
from rdflib.plugins.sparql.algebra import translateQuery
from rdflib.plugins.sparql.parser import parseQuery
from rdflib.plugins.sparql.parserutils import CompValue
from rdflib.plugins.sparql.sparql import Query
from rdflib.term import Node

from digital_thread_copilot.core.graph import DTC, GPCA, OSLC_QM, GraphRepository
from digital_thread_copilot.core.tools.artifacts import ToolError

NAME = "query_graph"
PREFIXES = {
    "dtc": str(DTC),
    "gpca": str(GPCA),
    "dcterms": str(DCTERMS),
    "oslc_qm": str(OSLC_QM),
    "rdf": str(RDF),
    "rdfs": str(RDFS),
    "xsd": str(XSD),
    "owl": str(OWL),
}
"""The only prefixes a query may use; they are declared for it, so a query needs no PREFIX line."""
ROW_LIMIT = 200
"""Rows returned at most; `truncated` tells the model that the query had more."""
TIMEOUT = 10.0
"""Seconds a query may run before it is stopped."""
MAX_LENGTH = 4000
EXAMPLE = (
    "SELECT ?id (COUNT(?r) AS ?n) WHERE { ?e dtc:satisfies ?r ; dcterms:identifier ?id } GROUP BY ?id "
    "HAVING (COUNT(?r) > 1)"
)
"""The example query of the description: model elements that satisfy more than one requirement."""
DESCRIPTION = (
    "Run one read-only SPARQL SELECT query on the digital thread graph and return its rows (at most "
    f"{ROW_LIMIT}). Use it only when no other tool answers the question. Prefixes already declared: "
    f"{', '.join(PREFIXES)}. Classes: dtc:Requirement, dtc:PartDefinition, dtc:TestCase, dtc:TestResult; links: "
    "dtc:satisfies, dtc:verifies, dtc:dependsOn, dtc:reportsOn; identifier in dcterms:identifier, status of a "
    "result in oslc_qm:status. Select dcterms:identifier to name artifacts. Example, model elements that satisfy "
    f"more than one requirement: {EXAMPLE}"
)
INPUT_SCHEMA = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "title": "query_graph input",
    "type": "object",
    "properties": {
        "query": {
            "type": "string",
            "minLength": 1,
            "maxLength": MAX_LENGTH,
            "description": "One SPARQL SELECT query; the prefixes of the ontology need no PREFIX line",
        },
    },
    "required": ["query"],
    "additionalProperties": False,
}
OUTPUT_SCHEMA = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "title": "query_graph output",
    "type": "object",
    "properties": {
        "variables": {"type": "array", "items": {"type": "string"}},
        "rows": {
            "type": "array",
            "maxItems": ROW_LIMIT,
            "items": {"type": "object", "additionalProperties": {"anyOf": [{"type": "string"}, {"type": "null"}]}},
        },
        "row_count": {"type": "integer", "minimum": 0},
        "truncated": {"type": "boolean"},
    },
    "required": ["variables", "rows", "row_count", "truncated"],
    "additionalProperties": False,
}
_NAMESPACES = {prefix: rdflib.Namespace(iri) for prefix, iri in PREFIXES.items()}
_FORBIDDEN = {
    "ServiceGraphPattern": "SERVICE (federated query) is not allowed: the query reads the local graph only",
}


def _refuse(message: str) -> ToolError:
    return ToolError(f"{NAME}: {message}")


def _walk(value: object):
    """Every CompValue of the parse tree of a query."""
    if isinstance(value, CompValue):
        yield value
        for child in value.values():
            yield from _walk(child)
    elif isinstance(value, (list, tuple, ParseResults)):
        for child in value:
            yield from _walk(child)


def prepare(query: str) -> Query:
    """The query, parsed and translated with the fixed prefixes; ToolError unless it is one read-only SELECT
    query on the local graph that uses only the fixed prefixes.

    Keys of the parse tree are read with `dict.get`: `CompValue.get` returns the key itself for a missing key.
    """
    try:
        parsed = parseQuery(query)
        prologue, body = parsed
    except Exception as error:  # pyparsing raises ParseException; an update or two queries do not parse either
        first = query.lstrip().split(None, 1)[0].upper() if query.strip() else ""
        if first in {"INSERT", "DELETE", "LOAD", "CLEAR", "DROP", "CREATE", "ADD", "MOVE", "COPY", "WITH"}:
            raise _refuse(f"{first} is not allowed: the graph is read-only, write one SELECT query") from error
        raise _refuse(f"the query does not parse as one SPARQL query: {error}") from error
    for declaration in prologue:
        if declaration.name == "Base":
            raise _refuse("BASE is not allowed: use the fixed prefixes")
        prefix, iri = dict.get(declaration, "prefix") or "", str(declaration["iri"])
        if PREFIXES.get(prefix) != iri:
            raise _refuse(
                f"PREFIX {prefix}: <{iri}> is not allowed; the prefixes are fixed: "
                + ", ".join(f"{name}: <{value}>" for name, value in PREFIXES.items())
            )
    if body.name != "SelectQuery":
        kind = body.name.removesuffix("Query").upper()
        raise _refuse(f"{kind} is not allowed: write one SELECT query")
    if dict.get(body, "datasetClause"):
        raise _refuse("FROM and FROM NAMED are not allowed: the query reads the local graph only")
    for part in _walk(body):
        if part.name in _FORBIDDEN:
            raise _refuse(_FORBIDDEN[part.name])
        if part.name == "pname" and dict.get(part, "prefix") not in PREFIXES:
            used = f"{dict.get(part, 'prefix') or ''}:{dict.get(part, 'localname') or ''}"
            raise _refuse(f"unknown prefix in {used}; the prefixes are fixed: {', '.join(PREFIXES)}")
    try:
        return translateQuery(parsed, initNs=_NAMESPACES)
    except Exception as error:  # for example a variable projected twice or an aggregate without GROUP BY
        raise _refuse(f"the query is not valid: {error}") from error


def variables(prepared: Query) -> list[str]:
    """Names of the projected variables, in the order of the cells of a row (SELECT *: the pattern's variables)."""
    return [str(variable) for variable in dict.get(prepared.algebra, "PV") or []]


def _text(node: Node | None) -> str | None:
    """A cell of a row: a prefixed name for an IRI of a fixed prefix, the IRI otherwise, the lexical value of a
    literal, `_:` and the label of a blank node, None for an unbound variable."""
    if node is None:
        return None
    if isinstance(node, rdflib.URIRef):
        for prefix, iri in PREFIXES.items():
            if str(node).startswith(iri) and len(str(node)) > len(iri):
                return f"{prefix}:{str(node)[len(iri) :]}"
        return str(node)
    if isinstance(node, rdflib.BNode):
        return f"_:{node}"
    return str(node)


def _stop(thread: threading.Thread) -> None:
    """Raise TimeoutError inside `thread` (the evaluation of rdflib is pure Python, so it stops at the next line)."""
    ctypes.pythonapi.PyThreadState_SetAsyncExc(ctypes.c_ulong(thread.ident), ctypes.py_object(TimeoutError))


def _evaluate(repository: GraphRepository, prepared: Query, timeout: float) -> list[tuple[Node, ...]]:
    """Rows of the prepared query; ToolError if it fails or runs past `timeout`.

    The prepared query, not its text, goes to the repository (rdflib accepts both): the variables of its rows are
    then exactly those of `variables(prepared)`, and the prefixes are the fixed ones whatever the graph binds.
    """
    outcome: dict[str, object] = {}

    def work() -> None:
        try:
            outcome["rows"] = repository.query(prepared)  # type: ignore[arg-type]
        except BaseException as error:  # noqa: BLE001 - every failure goes back to the model as a ToolError
            outcome["error"] = error

    worker = threading.Thread(target=work, name=f"{NAME}-worker", daemon=True)
    worker.start()
    worker.join(timeout)
    if worker.is_alive():
        _stop(worker)
        worker.join(1.0)
        raise _refuse(f"the query ran for more than {timeout:g} s and was stopped; write a narrower query")
    error = outcome.get("error")
    if isinstance(error, TimeoutError):
        raise _refuse(f"the query ran for more than {timeout:g} s and was stopped; write a narrower query")
    if error is not None:
        raise _refuse(f"the query failed: {error}") from error
    return outcome["rows"]  # type: ignore[return-value]


def run(repository: GraphRepository, query: str) -> dict:
    prepared = prepare(query)
    names = variables(prepared)
    rows = _evaluate(repository, prepared, TIMEOUT)
    kept = rows[:ROW_LIMIT]
    return {
        "variables": names,
        "rows": [{name: _text(cell) for name, cell in zip(names, row, strict=True)} for row in kept],
        "row_count": len(rows),
        "truncated": len(rows) > ROW_LIMIT,
    }
