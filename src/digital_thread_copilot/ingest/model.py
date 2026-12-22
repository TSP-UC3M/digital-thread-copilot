"""Adapter of the SysML v2 model (ADR-0004) to RDF, for the ingestion pipeline (plan step G2).

Parsed with sysmlpy, the parser chosen in D3. Part definitions, satisfy relationships and the dependencies
of the model (decision G2-FIRST); since version 2 (plan step X16), also the port definitions, the ports of
each part definition and the requirement usages. The requirement nodes come from the requirements YAML
(G1): the model only links to them by short name. Every definition is named by its short name
(`<'GPCA-ME02'>`), as in the reference links. A requirement usage (`requirement r01 : NoDeliveryWhenOff;`)
has no short name: it gets no identifier, is not an artifact for the tools, and points to its requirement
with `dtc:usageOf`; the satisfy relationships stay on the requirement, as before.
"""

import re
from pathlib import Path

import rdflib
import sysmlpy
from rdflib.namespace import DCTERMS, RDF

from digital_thread_copilot.core.graph import DTC, THREAD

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
    port_defs = {c.name: c for c in children if type(c).__name__ == "Port" and c._is_definition}
    part_ids = {name: short_name(part, "part") for name, part in part_defs.items()}
    port_ids = {name: short_name(port, "port") for name, port in port_defs.items()}

    graph = rdflib.Graph()
    for definitions, ids, rdf_class in (
        (part_defs, part_ids, DTC.PartDefinition),
        (port_defs, port_ids, DTC.PortDefinition),
    ):
        for name, definition in definitions.items():
            node = THREAD[ids[name]]
            graph.add((node, RDF.type, rdf_class))
            graph.add((node, DCTERMS.identifier, rdflib.Literal(ids[name])))
            graph.add((node, DCTERMS.title, rdflib.Literal(name)))
            if definition.doc:
                graph.add((node, DCTERMS.description, rdflib.Literal(definition.doc)))

    for name, part in part_defs.items():
        for port in (child for child in part.children if type(child).__name__ == "Port"):
            definition = lookup(port_defs, port._typed_by_name, "port definition")
            graph.add((THREAD[part_ids[name]], DTC.hasPort, THREAD[port_ids[definition.name]]))

    for usage in (r for r in requirements if not r._is_definition and r.name and not r.requirement):
        requirement = lookup(requirement_ids, usage._typed_by_name, "requirement definition")
        node = THREAD[f"{requirement}/{usage.name}"]
        graph.add((node, RDF.type, DTC.RequirementUsage))
        graph.add((node, DCTERMS.title, rdflib.Literal(usage.name)))
        graph.add((node, DTC.usageOf, THREAD[requirement]))

    for satisfy in (r for r in requirements if r.requirement):
        requirement = lookup(usage_ids, satisfy.requirement, "requirement usage")
        for chain in satisfy.satisfying:
            part = satisfying_part(chain, part_defs, part_usages)
            graph.add((THREAD[part_ids[part]], DTC.satisfies, THREAD[requirement]))

    names = {**part_ids, **usage_ids}
    for dependency in (c for c in children if type(c).__name__ == "Dependency"):
        for client in dependency.clients:
            for supplier in dependency.suppliers:
                source = lookup(names, client, "dependency client")
                target = lookup(names, supplier, "dependency supplier")
                graph.add((THREAD[source], DTC.dependsOn, THREAD[target]))
    return graph


def short_name(definition, kind: str) -> str:
    """Short name of a part or port definition; sysmlpy 0.106.1 keeps it in the grammar tree only."""
    declared = definition.grammar.definition.declaration.identification.declaredShortName
    match = SHORT_NAME.match(declared or "")
    if not match:
        raise ValueError(f"{kind} definition {definition.name} has no short name")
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
