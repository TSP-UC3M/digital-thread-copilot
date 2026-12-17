"""Generate docs/04-ontology.md from the ontology, its questions and its SHACL shapes (plan steps E1, E2).

    python scripts/ontology_page.py            write docs/04-ontology.md
    python scripts/ontology_page.py --check    exit 1 if docs/04-ontology.md is not up to date

Run it from the repository root. Inputs: ontology/digital-thread.ttl, the SPARQL files of
ontology/competency-questions/ and shapes/digital-thread-shapes.ttl. The page is never edited by hand;
a unit test checks that it is up to date. A question whose second line is `# status: v2` was added for
version 2: its heading is marked `{ .v2 }` (decision V2-TEAL). A term of the ontology with
`owl:versionInfo "v2"` was added for version 2: its rows (term, shape rules) sit in `<span class="v2">`.
"""

import pathlib
import sys

import rdflib
from rdflib.namespace import OWL, RDF, RDFS

ROOT = pathlib.Path(__file__).resolve().parents[1]
ONTOLOGY = ROOT / "ontology" / "digital-thread.ttl"
QUESTIONS = ROOT / "ontology" / "competency-questions"
V2_MARK = "# status: v2"
V2_TERM = rdflib.Literal("v2")
SHAPES = ROOT / "shapes" / "digital-thread-shapes.ttl"
SH = rdflib.Namespace("http://www.w3.org/ns/shacl#")
OUTPUT = ROOT / "docs" / "04-ontology.md"
DTC = rdflib.Namespace("https://tsp-uc3m.github.io/digital-thread-copilot/ontology#")
OSLC = ("http://open-services.net/ns/rm#", "http://open-services.net/ns/qm#")
RELATIONS = ((RDFS.subClassOf, "subclass of"), (RDFS.subPropertyOf, "subproperty of"), (OWL.inverseOf, "inverse of"))
# Terms used as they are, without a local copy (also listed at the end of the ontology file).
REUSED = (
    ("dcterms:identifier", "Identifier of the artifact, unique in the graph"),
    ("dcterms:title", "Short name"),
    ("dcterms:description", "Text of the requirement, description of the element"),
    ("dcterms:source", "Where the artifact comes from (document, section, identifier)"),
    ("oslc_qm:status", 'State of a test result: "passed", "failed" or "not-run"'),
)


def load() -> rdflib.Graph:
    """Return the ontology as an rdflib graph."""
    graph = rdflib.Graph()
    graph.parse(ONTOLOGY, format="turtle")
    return graph


def local_terms(graph: rdflib.Graph, kind: rdflib.URIRef) -> list[rdflib.URIRef]:
    """Return the terms of the project namespace declared with rdf:type kind, sorted."""
    return sorted(term for term in graph.subjects(RDF.type, kind) if str(term).startswith(str(DTC)))


def name(graph: rdflib.Graph, term: rdflib.term.Node) -> str:
    """Return the prefixed name of a term, between backticks."""
    return f"`{graph.qname(term)}`" if isinstance(term, rdflib.URIRef) else ""


def text(graph: rdflib.Graph, term: rdflib.URIRef, predicate: rdflib.URIRef) -> str:
    """Return one literal of a term, empty when there is none."""
    value = graph.value(term, predicate)
    return str(value) if value is not None else ""


def oslc_mapping(graph: rdflib.Graph) -> list[tuple[str, str, str]]:
    """Return (our term, OSLC term, relation) for every link of a local term to an OSLC term."""
    rows = []
    for subject in sorted(set(graph.subjects())):
        if not str(subject).startswith(str(DTC)):
            continue
        for predicate, relation in RELATIONS:
            for target in sorted(graph.objects(subject, predicate)):
                if str(target).startswith(OSLC):
                    rows.append((name(graph, subject), name(graph, target), relation))
    return rows


def questions() -> list[tuple[str, str, bool]]:
    """Return (title, query, added for version 2) for each competency question, in file order."""
    result = []
    for path in sorted(QUESTIONS.glob("*.rq")):
        lines = path.read_text(encoding="utf-8").splitlines()
        v2 = lines[1:2] == [V2_MARK]
        result.append((lines[0].removeprefix("# "), "\n".join(lines[2 if v2 else 1 :]), v2))
    return result


def v2_terms(graph: rdflib.Graph) -> set[str]:
    """Return the prefixed names, between backticks, of the terms added for version 2."""
    return {name(graph, term) for term in graph.subjects(OWL.versionInfo, V2_TERM)}


def row(cells: list[str], v2: bool = False) -> str:
    """Return a table row; the non-empty cells of a row added for version 2 sit in a span of class v2."""
    if v2:
        cells = [f'<span class="v2">{cell}</span>' if cell else cell for cell in cells]
    return "| " + " | ".join(cells) + " |"


def shape_rules() -> list[tuple[str, str, str]]:
    """Return (target, path, message) for each constraint of the SHACL shapes; path is empty for a node rule."""
    graph = rdflib.Graph()
    graph.parse(SHAPES, format="turtle")
    rows = []
    for shape in sorted(graph.subjects(RDF.type, SH.NodeShape)):
        target = graph.value(shape, SH.targetClass) or graph.value(shape, SH.targetSubjectsOf)
        label = name(graph, target) if graph.value(shape, SH.targetClass) else f"subjects of {name(graph, target)}"
        constraints = [
            (name(graph, graph.value(prop, SH.path)), text(graph, prop, SH.message))
            for prop in graph.objects(shape, SH.property)
        ]
        if graph.value(shape, SH.message) is not None:
            constraints.append(("", text(graph, shape, SH.message)))
        rows += [(label, path, message) for path, message in sorted(constraints)]
    return rows


def render() -> str:
    """Return the Markdown text of the page."""
    graph = load()
    v2 = v2_terms(graph)
    ontology = next(graph.subjects(RDF.type, OWL.Ontology))
    out = [
        "# Ontology",
        "",
        "<!-- Generated by scripts/ontology_page.py from ontology/; do not edit by hand. -->",
        "",
        f"{text(graph, ontology, rdflib.URIRef('http://purl.org/dc/terms/description'))} "
        f"Version {text(graph, ontology, OWL.versionInfo)}, namespace `{DTC}`, file `ontology/digital-thread.ttl`.",
        "",
        "The SysML v2 column gives the name of the metaclass that instances come from: a name, not a link.",
        "Why local terms mapped to OSLC rather than the OSLC terms directly: "
        "[ADR-0018](adr/0018-ontology-vocabulary-oslc-mapping.md).",
        "",
        "## Classes",
        "",
        "| Term | Label | Subclass of | SysML v2 | Comment |",
        "| --- | --- | --- | --- | --- |",
    ]
    for term in local_terms(graph, OWL.Class):
        parents = ", ".join(name(graph, parent) for parent in sorted(graph.objects(term, RDFS.subClassOf)))
        cells = [name(graph, term), text(graph, term, RDFS.label), parents, text(graph, term, DTC.sysmlMetaclass)]
        out.append(row([*cells, text(graph, term, RDFS.comment)], name(graph, term) in v2))
    out += ["", "## Object properties", "", "| Term | Label | Domain | Range | Comment |"]
    out.append("| --- | --- | --- | --- | --- |")
    for term in local_terms(graph, OWL.ObjectProperty):
        cells = [name(graph, term), text(graph, term, RDFS.label), name(graph, graph.value(term, RDFS.domain))]
        cells += [name(graph, graph.value(term, RDFS.range)), text(graph, term, RDFS.comment)]
        out.append(row(cells, name(graph, term) in v2))
    out += ["", "## Verification methods", "", "| Individual | Label | Comment |", "| --- | --- | --- |"]
    for term in local_terms(graph, OWL.NamedIndividual):
        out.append(f"| {name(graph, term)} | {text(graph, term, RDFS.label)} | {text(graph, term, RDFS.comment)} |")
    out += ["", "## Alignment with OSLC", "", "| Our term | OSLC term | Relation |", "| --- | --- | --- |"]
    out += [f"| {ours} | {theirs} | {relation} |" for ours, theirs, relation in oslc_mapping(graph)]
    out += ["", "Terms reused as they are, without a local copy:", "", "| Term | Use |", "| --- | --- |"]
    out += [f"| `{term}` | {use} |" for term, use in REUSED]
    out += [
        "",
        "## SHACL shapes",
        "",
        "File `shapes/digital-thread-shapes.ttl`. Validation runs with the ontology as ontology graph and without "
        "RDFS or OWL inference: with inference, the range of a property would type a missing target and hide a "
        "dangling link.",
        "",
        "| Target | Path | Rule |",
        "| --- | --- | --- |",
    ]
    out += [
        row([target, path, message], any(term in f"{target} {path}" for term in v2))
        for target, path, message in shape_rules()
    ]
    out += ["", "## Competency questions", "", "Each query returns at least one row on the example graph."]
    out += [
        "",
        "Since version 2, ten questions instead of five (CQ06 to CQ10 added). Each query is also run on the graph "
        "that the ingestion builds from `data/gpca`, and its rows are checked in "
        "`tests/unit/test_ontology_case_study.py`.",
        "{ .v2 }",
    ]
    for title, query, v2 in questions():
        out += ["", f"### {title}" + (" { .v2 }" if v2 else ""), "", "```sparql", query, "```"]
    return "\n".join(out) + "\n"


def main(argv: list[str]) -> int:
    page = render()
    if argv == ["--check"]:
        current = OUTPUT.read_text(encoding="utf-8") if OUTPUT.exists() else ""
        if current != page:
            print(f"{OUTPUT.relative_to(ROOT)} is not up to date: run python scripts/ontology_page.py")
            return 1
        return 0
    if argv:
        print(__doc__)
        return 2
    OUTPUT.write_text(page, encoding="utf-8", newline="\n")
    print(f"Wrote {OUTPUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
