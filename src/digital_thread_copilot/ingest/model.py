"""Adapter of the SysML v2 model (ADR-0004) to RDF, for the ingestion pipeline (plan step G2).

Parsed with sysmlpy, the parser chosen in D3. Rule of fallback G (T1-FG): part definitions and satisfy
relationships only, plus the dependencies of the model (decision G2-FIRST); ports and requirement usages
are not ingested. The requirement nodes come from the requirements YAML (G1): the model only links to them
by short name. Every element is named by its short name (`<'GPCA-ME02'>`), as in the reference links.
"""

import re
from pathlib import Path

import rdflib
import sysmlpy
from rdflib.namespace import DCTERMS, RDF

from digital_thread_copilot.core.graph import DTC, GPCA

SHORT_NAME = re.compile(r"^<'([^']+)'>$")


class ModelAdapter:
    """Reads a `.sysml` file; raises ValueError on a syntax error or an unresolved name."""

    name = "sysml-model"

    def read(self, path: Path) -> rdflib.Graph:
        try:
            model = sysmlpy.loads(path.read_text(encoding="utf-8"))
        except sysmlpy.SysMLSyntaxError as error:
            raise ValueError(f"SysML v2 syntax error: {error}") from error
        return map_model(model)


def map_model(model) -> rdflib.Graph:
    """Map the elements of every package of a parsed model to RDF."""
    children = [child for package in model.packages for child in package.children]
    part_defs = {c.name: c for c in children if type(c).__name__ == "Part" and c._is_definition}
    part_usages = {c.name: c for c in children if type(c).__name__ == "Part" and not c._is_definition}
    requirements = [c for c in children if type(c).__name__ == "Requirement"]
    requirement_ids = {r.name: r.req_shortname.strip("'") for r in requirements if r._is_definition}
    usage_ids = {
        r.name: requirement_ids[r._typed_by_name]
        for r in requirements
        if not r._is_definition and r.name and r._typed_by_name in requirement_ids
    }
    part_ids = {name: short_name(part) for name, part in part_defs.items()}

    graph = rdflib.Graph()
    for name, part in part_defs.items():
        node = GPCA[part_ids[name]]
        graph.add((node, RDF.type, DTC.PartDefinition))
        graph.add((node, DCTERMS.identifier, rdflib.Literal(part_ids[name])))
        graph.add((node, DCTERMS.title, rdflib.Literal(name)))
        if part.doc:
            graph.add((node, DCTERMS.description, rdflib.Literal(part.doc)))

    for satisfy in (r for r in requirements if r.requirement):
        requirement = lookup(usage_ids, satisfy.requirement, "requirement usage")
        for chain in satisfy.satisfying:
            part = satisfying_part(chain, part_defs, part_usages)
            graph.add((GPCA[part_ids[part]], DTC.satisfies, GPCA[requirement]))

    names = {**part_ids, **usage_ids}
    for dependency in (c for c in children if type(c).__name__ == "Dependency"):
        for client in dependency.clients:
            for supplier in dependency.suppliers:
                source = lookup(names, client, "dependency client")
                target = lookup(names, supplier, "dependency supplier")
                graph.add((GPCA[source], DTC.dependsOn, GPCA[target]))
    return graph


def short_name(part) -> str:
    """Short name of a definition; sysmlpy 0.106.1 keeps it in the grammar tree only."""
    declared = part.grammar.definition.declaration.identification.declaredShortName
    match = SHORT_NAME.match(declared or "")
    if not match:
        raise ValueError(f"part definition {part.name} has no short name")
    return match.group(1)


def satisfying_part(chain: str, part_defs: dict, part_usages: dict) -> str:
    """Name of the part definition behind `pump.modeController` (feature chain, decision D3-SAT) or `modeController`."""
    *owners, feature = chain.split(".")
    scope = part_usages
    if owners:
        owner = lookup(part_usages, owners[-1], "part usage")
        definition = lookup(part_defs, owner._typed_by_name, "part definition")
        scope = {child.name: child for child in definition.children if type(child).__name__ == "Part"}
    usage = lookup(scope, feature, "part usage")
    return lookup(part_defs, usage._typed_by_name, "part definition").name


def lookup(table: dict, key, kind: str):
    if key not in table:
        raise ValueError(f"unresolved {kind}: {key}")
    return table[key]
