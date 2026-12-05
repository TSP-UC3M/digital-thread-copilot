"""Picture of the subgraph of one answer, as an SVG document (plan step H9, FR-UI-02).

Drawn from `ui.subgraph` only: the artifacts and links that the tools of the accepted turn returned. One column per
kind of artifact, in the order of the trace (model element, requirement, test case, test result); each link is drawn
in the direction the trace reads it, with its words (`satisfies`, `verified by`, `result`, `depends on`), and the
links of `impact`, which give no path, are dashed. A kind is told by its column, its shape and its colour, not by
colour alone; the artifacts the tools were asked about have a thicker border. The SVG is written by hand: no
drawing library. No Chainlit here.
"""

from xml.sax.saxutils import escape, quoteattr

from digital_thread_copilot.ui.assets import KIND_COLOURS, KIND_LABELS, STATUS_COLOURS
from digital_thread_copilot.ui.subgraph import AFFECTS, KINDS, READING, Subgraph

COLUMNS = (*KINDS, "artifact")
NODE_WIDTH = 168
NODE_HEIGHT = 44
COLUMN_GAP = 92
ROW_GAP = 18
MARGIN = 28
HEADER = 34
LEGEND = 44
ARC_ROOM = 70
BAND_STEP = 8
APART = 24
"""How far a link of `impact` bends away from another link between the same two artifacts."""
LEGEND_ITEM = 130
LEGEND_AFFECTS = 190
LEGEND_FOCUS = 110
TITLE_LENGTH = 22
FONT = "Inter, Segoe UI, Helvetica, Arial, sans-serif"

SHAPES = {"model_element": 0, "requirement": 10, "test_case": 22, "test_result": 4, "artifact": 0}
"""Corner radius of the box of each kind: square, rounded, pill, slightly rounded."""
DASHES = {"test_result": "5 3"}
"""Border of a test result: dashed, so that it differs from a model element without colour."""


def _short(text: str) -> str:
    return text if len(text) <= TITLE_LENGTH else text[: TITLE_LENGTH - 3].rstrip() + "..."


def _column(kind: str) -> int:
    return COLUMNS.index(kind) if kind in COLUMNS else len(COLUMNS)


def _long_links(graph: Subgraph) -> list:
    """Links that skip a column (only `affects` in practice): drawn through the band above the artifacts."""
    kinds = {node.id: node.kind for node in graph.nodes}
    present = sorted({_column(kind) for kind in kinds.values()})
    return [
        edge
        for edge in graph.edges
        if abs(present.index(_column(kinds[edge.source])) - present.index(_column(kinds[edge.target]))) > 1
    ]


def _band(graph: Subgraph) -> float:
    count = len(_long_links(graph))
    return BAND_STEP * count + 12 if count else 0


def _same_column(graph: Subgraph) -> bool:
    kinds = {node.id: node.kind for node in graph.nodes}
    return any(kinds[edge.source] == kinds[edge.target] for edge in graph.edges)


def _layout(graph: Subgraph) -> dict[str, tuple[float, float]]:
    """Top left corner of each artifact: one column per kind present, artifacts sorted by identifier.

    A link between two artifacts of the same column is drawn as an arc on the left of the column: the columns then
    leave room for it.
    """
    columns = [kind for kind in COLUMNS if any(node.kind == kind for node in graph.nodes)]
    left = MARGIN + (ARC_ROOM if _same_column(graph) else 0)
    top = MARGIN + HEADER + _band(graph)
    places = {}
    for column, kind in enumerate(columns):
        nodes = sorted(node.id for node in graph.nodes if node.kind == kind)
        for row, identifier in enumerate(nodes):
            places[identifier] = (
                left + column * (NODE_WIDTH + COLUMN_GAP),
                top + row * (NODE_HEIGHT + ROW_GAP),
            )
    for node in graph.nodes:  # a kind outside COLUMNS: last column
        places.setdefault(node.id, (left + len(columns) * (NODE_WIDTH + COLUMN_GAP), top))
    return places


def _link(
    start: tuple[float, float],
    end: tuple[float, float],
    words: str,
    dashed: bool,
    band: float | None = None,
    apart: bool = False,
) -> str:
    """One link; `band` is the height of its own lane above the artifacts when it skips a column.

    `apart` bends the link away from another link between the same two artifacts (a link of `impact` next to a
    link of `trace`), so that neither hides the other.
    """
    (x1, y1), (x2, y2) = start, end
    y1, y2 = y1 + NODE_HEIGHT / 2, y2 + NODE_HEIGHT / 2
    if band is not None:  # out of its column into the gap, up to its lane, across, down into the gap, in
        forward = x2 > x1
        out_x = x1 + NODE_WIDTH if forward else x1
        in_x = x2 if forward else x2 + NODE_WIDTH
        gap = COLUMN_GAP / 2 if forward else -COLUMN_GAP / 2
        path = (
            f"M {out_x:g} {y1:g} L {out_x + gap:g} {y1:g} L {out_x + gap:g} {band:g} "
            f"L {in_x - gap:g} {band:g} L {in_x - gap:g} {y2:g} L {in_x:g} {y2:g}"
        )
        label = (out_x + in_x) / 2, band - 3
        anchor = "middle"
    elif x1 == x2:  # same column: an arc on the left side of the column
        bend = x1 - 36 - abs(y2 - y1) / 8 - (APART if apart else 0)
        path = f"M {x1:g} {y1:g} C {bend:g} {y1:g}, {bend:g} {y2:g}, {x1:g} {y2:g}"
        label = (bend + x1) / 2 - 4, (y1 + y2) / 2
        anchor = "end"
    else:
        if x2 > x1:
            x1, x2 = x1 + NODE_WIDTH, x2
        else:
            x2 = x2 + NODE_WIDTH
        middle = (x1 + x2) / 2
        lift = APART if apart else 0
        path = f"M {x1:g} {y1:g} C {middle:g} {y1 - lift:g}, {middle:g} {y2 - lift:g}, {x2:g} {y2:g}"
        label = middle, (y1 + y2) / 2 - 4
        anchor = "middle"
    dash = ' stroke-dasharray="6 4"' if dashed else ""
    text = (
        ""
        if dashed  # the dashed links of `impact` are named once, in the legend
        else f'<text x="{label[0]:g}" y="{label[1]:g}" text-anchor="{anchor}" font-size="11" fill="#424242">'
        f"{escape(words)}</text>"
    )
    return (
        f'<path d="{path}" fill="none" stroke="#616161" stroke-width="1.5"{dash} '
        f'stroke-linejoin="round" marker-end="url(#arrow)"/>{text}'
    )


def svg(graph: Subgraph) -> str:
    """The picture of `graph`; an empty string when the answer returned no artifact."""
    if not graph.nodes:
        return ""
    places = _layout(graph)
    width = max(max(x for x, _ in places.values()) + NODE_WIDTH + MARGIN, _legend_width(graph))
    height = max(y for _, y in places.values()) + NODE_HEIGHT + MARGIN + LEGEND
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width:g}" height="{height:g}" '
        f'viewBox="0 0 {width:g} {height:g}" font-family={quoteattr(FONT)} role="img" '
        'aria-label="Subgraph of the answer">',
        "<defs><marker id='arrow' viewBox='0 0 10 10' refX='10' refY='5' markerWidth='7' markerHeight='7' "
        "orient='auto-start-reverse'><path d='M 0 0 L 10 5 L 0 10 z' fill='#616161'/></marker></defs>",
        f'<rect width="{width:g}" height="{height:g}" rx="10" fill="#ffffff"/>',
    ]
    for kind in COLUMNS:
        xs = {places[node.id][0] for node in graph.nodes if node.kind == kind}
        if xs:
            parts.append(
                f'<text x="{min(xs) + NODE_WIDTH / 2:g}" y="{MARGIN + 14:g}" text-anchor="middle" font-size="13" '
                f'font-weight="600" fill="#212121">{escape(KIND_LABELS.get(kind, kind))}s</text>'
            )
    lanes = {edge: MARGIN + HEADER + 4 + BAND_STEP * index for index, edge in enumerate(_long_links(graph))}
    traced = {frozenset((edge.source, edge.target)) for edge in graph.edges if edge.relation != AFFECTS}
    for edge in graph.edges:
        words, backward = READING.get(edge.relation, (edge.relation, False))
        start, end = (edge.target, edge.source) if backward else (edge.source, edge.target)
        apart = edge.relation == AFFECTS and frozenset((edge.source, edge.target)) in traced
        link = _link(places[start], places[end], words, edge.relation == AFFECTS, lanes.get(edge), apart)
        parts.append(
            f"<g data-source={quoteattr(start)} data-target={quoteattr(end)} data-relation={quoteattr(edge.relation)}>"
            f"{link}</g>"
        )
    for node in graph.nodes:
        x, y = places[node.id]
        colour = KIND_COLOURS.get(node.kind, KIND_COLOURS["artifact"])
        border = 3 if node.id in graph.focus else 1.5
        dash = f' stroke-dasharray="{DASHES[node.kind]}"' if node.kind in DASHES else ""
        tooltip = " ".join(part for part in (node.id, node.title, node.status) if part)
        second = node.status if node.status else _short(node.title)
        second_colour = STATUS_COLOURS.get(node.status, "#424242")
        parts.append(
            f"<g data-id={quoteattr(node.id)} data-kind={quoteattr(node.kind)}><title>{escape(tooltip)}</title>"
            f'<rect x="{x:g}" y="{y:g}" width="{NODE_WIDTH}" height="{NODE_HEIGHT}" '
            f'rx="{SHAPES.get(node.kind, 0)}" fill="#ffffff" stroke="{colour}" stroke-width="{border}"{dash}/>'
            f'<rect x="{x + 5:g}" y="{y + 8:g}" width="4" height="{NODE_HEIGHT - 16}" rx="2" fill="{colour}"/>'
            f'<text x="{x + 14:g}" y="{y + 18:g}" font-size="13" font-weight="600" fill="#212121">'
            f"{escape(node.id)}</text>"
            f'<text x="{x + 14:g}" y="{y + 34:g}" font-size="11" fill="{second_colour}">{escape(second)}</text></g>'
        )
    parts.append(_legend(graph, height))
    parts.append("</svg>\n")
    return "".join(parts)


def _legend_width(graph: Subgraph) -> float:
    kinds = sum(1 for kind in COLUMNS if any(node.kind == kind for node in graph.nodes))
    affects = any(edge.relation == AFFECTS for edge in graph.edges)
    return 2 * MARGIN + kinds * LEGEND_ITEM + (LEGEND_AFFECTS if affects else 0) + (LEGEND_FOCUS if graph.focus else 0)


def _legend(graph: Subgraph, height: float) -> str:
    y = height - MARGIN
    items = []
    x = MARGIN
    for kind in COLUMNS:
        if not any(node.kind == kind for node in graph.nodes):
            continue
        colour = KIND_COLOURS[kind]
        dash = f' stroke-dasharray="{DASHES[kind]}"' if kind in DASHES else ""
        items.append(
            f'<rect x="{x:g}" y="{y - 11:g}" width="22" height="14" rx="{min(SHAPES[kind], 7)}" fill="#ffffff" '
            f'stroke="{colour}" stroke-width="1.5"{dash}/>'
            f'<text x="{x + 28:g}" y="{y:g}" font-size="11" fill="#424242">{escape(KIND_LABELS[kind])}</text>'
        )
        x += LEGEND_ITEM
    if any(edge.relation == AFFECTS for edge in graph.edges):
        items.append(
            f'<line x1="{x:g}" y1="{y - 4:g}" x2="{x + 22:g}" y2="{y - 4:g}" stroke="#616161" '
            'stroke-width="1.5" stroke-dasharray="6 4"/>'
            f'<text x="{x + 28:g}" y="{y:g}" font-size="11" fill="#424242">affected (impact, no path)</text>'
        )
        x += LEGEND_AFFECTS
    if graph.focus:
        items.append(
            f'<rect x="{x:g}" y="{y - 11:g}" width="22" height="14" fill="#ffffff" stroke="#212121" stroke-width="3"/>'
            f'<text x="{x + 28:g}" y="{y:g}" font-size="11" fill="#424242">asked about</text>'
        )
    return f'<g data-legend="true">{"".join(items)}</g>'
