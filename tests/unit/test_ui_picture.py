"""Picture of the subgraph of an answer (plan step H9, FR-UI-02), on a small graph written by hand.

The SVG is read back as XML: each artifact is a group `data-id` with its kind, each link a group `data-source`,
`data-target`, `data-relation`, drawn in the direction the trace reads it.
"""

import xml.etree.ElementTree as ElementTree

import pytest

from digital_thread_copilot.copilot.guardrail import GuardedAnswer
from digital_thread_copilot.copilot.ports import Answer, ToolCall
from digital_thread_copilot.ui import picture, render, subgraph

SVG = "{http://www.w3.org/2000/svg}"
QUESTION = "Trace of GPCA-ME09 and results of GPCA-R03"


def link(relation: str, direction: str, identifier: str, kind: str, title: str = "") -> dict:
    return {"relation": relation, "direction": direction, "id": identifier, "kind": kind, "title": title}


TRACE = ToolCall(
    "trace",
    {"id": "GPCA-ME09"},
    {
        "artifact": {"id": "GPCA-ME09", "kind": "model_element", "title": "FlowSensor", "text": ""},
        "links": [
            link("depends-on", "incoming", "GPCA-ME03", "model_element", "InfusionController"),
            link("satisfies", "outgoing", "GPCA-R03", "requirement", "BasalFlowWithinTolerance & more"),
        ],
    },
)
RESULTS = ToolCall(
    "test_results",
    {"id": "GPCA-R03"},
    {
        "artifact": {"id": "GPCA-R03", "kind": "requirement"},
        "mode": "recorded",
        "results": [
            {
                "test_case": "GPCA-T03",
                "title": "Basal flow",
                "verifies": ["GPCA-R03"],
                "result": "GPCA-T03-RES",
                "status": "passed",
                "reason": "",
            }
        ],
    },
)
IMPACT = ToolCall(
    "impact",
    {"id": "GPCA-ME04"},
    {
        "changed": {"id": "GPCA-ME04", "kind": "model_element"},
        "model_elements": [],
        "requirements": ["GPCA-R04"],
        "test_cases": ["GPCA-T05"],
    },
)


def guarded(*calls: ToolCall) -> GuardedAnswer:
    turn = Answer(QUESTION, "text", (), calls)
    return GuardedAnswer(QUESTION, turn.text, (), (turn,), ())


def drawn(*calls: ToolCall) -> ElementTree.Element:
    return ElementTree.fromstring(picture.svg(subgraph.subgraph(guarded(*calls))))


def artifacts(root: ElementTree.Element) -> dict[str, ElementTree.Element]:
    return {group.get("data-id"): group for group in root.iter(f"{SVG}g") if group.get("data-id")}


def links(root: ElementTree.Element) -> set[tuple[str, str, str]]:
    return {
        (group.get("data-source"), group.get("data-relation"), group.get("data-target"))
        for group in root.iter(f"{SVG}g")
        if group.get("data-source")
    }


@pytest.mark.req("FR-UI-02")
def test_every_artifact_and_link_of_the_answer_is_drawn():
    root = drawn(TRACE, RESULTS)

    assert set(artifacts(root)) == {"GPCA-ME03", "GPCA-ME09", "GPCA-R03", "GPCA-T03", "GPCA-T03-RES"}
    assert links(root) == {
        ("GPCA-ME03", "depends-on", "GPCA-ME09"),
        ("GPCA-ME09", "satisfies", "GPCA-R03"),
        ("GPCA-R03", "verifies", "GPCA-T03"),
        ("GPCA-T03", "reports-on", "GPCA-T03-RES"),
    }, "drawn in the direction the trace reads them: requirement, then test case, then result"


@pytest.mark.req("FR-UI-02")
def test_kinds_are_told_apart_by_column_and_shape_not_by_colour_alone():
    groups = artifacts(drawn(TRACE, RESULTS))

    def box(identifier: str) -> ElementTree.Element:
        return groups[identifier].find(f"{SVG}rect")

    assert {groups[identifier].get("data-kind") for identifier in groups} == set(subgraph.KINDS)
    columns = [float(box(identifier).get("x")) for identifier in ("GPCA-ME09", "GPCA-R03", "GPCA-T03", "GPCA-T03-RES")]
    assert columns == sorted(columns) and len(set(columns)) == 4, "one column per kind, in the order of the trace"
    shapes = {(box(i).get("rx"), box(i).get("stroke-dasharray")) for i in ("GPCA-ME09", "GPCA-R03", "GPCA-T03")}
    shapes.add((box("GPCA-T03-RES").get("rx"), box("GPCA-T03-RES").get("stroke-dasharray")))
    assert len(shapes) == 4


def test_the_artifact_asked_about_has_a_thicker_border_and_a_result_shows_its_status():
    groups = artifacts(drawn(TRACE, RESULTS))

    def border(identifier: str) -> float:
        return float(groups[identifier].find(f"{SVG}rect").get("stroke-width"))

    assert border("GPCA-ME09") > border("GPCA-ME03")
    assert "passed" in "".join(groups["GPCA-T03-RES"].itertext())
    assert "BasalFlowWithinTolerance & more" in groups["GPCA-R03"].find(f"{SVG}title").text, "escaped, then read back"


def test_impact_links_are_dashed_and_one_that_skips_a_column_goes_above_the_artifacts():
    root = drawn(IMPACT)
    paths = {
        group.get("data-target"): group.find(f"{SVG}path")
        for group in root.iter(f"{SVG}g")
        if group.get("data-relation") == subgraph.AFFECTS
    }

    assert set(paths) == {"GPCA-R04", "GPCA-T05"}
    assert all(path.get("stroke-dasharray") for path in paths.values())
    top = min(float(group.find(f"{SVG}rect").get("y")) for group in artifacts(root).values())
    lane = [float(value) for value in paths["GPCA-T05"].get("d").split()[1:] if value.replace(".", "").isdigit()]
    assert min(lane) < top, "the link from GPCA-ME04 to GPCA-T05 does not cross GPCA-R04"
    assert "affected" in "".join(root.find(f"{SVG}g[@data-legend='true']").itertext())


def test_an_impact_link_next_to_a_traced_link_is_drawn_apart():
    impact = ToolCall(
        "impact",
        {"id": "GPCA-ME09"},
        {
            "changed": {"id": "GPCA-ME09", "kind": "model_element"},
            "model_elements": ["GPCA-ME03"],
            "requirements": ["GPCA-R03"],
            "test_cases": [],
        },
    )
    root = drawn(TRACE, impact)
    paths: dict[tuple[str, str], list[str]] = {}
    for group in root.iter(f"{SVG}g"):
        if group.get("data-source"):
            pair = tuple(sorted((group.get("data-source"), group.get("data-target"))))
            paths.setdefault(pair, []).append(group.find(f"{SVG}path").get("d"))

    for pair in (("GPCA-ME03", "GPCA-ME09"), ("GPCA-ME09", "GPCA-R03")):
        assert len(paths[pair]) == 2 and len(set(paths[pair])) == 2, f"both links of {pair} are seen"


def test_no_artifact_no_picture():
    replaced = GuardedAnswer(QUESTION, "No supporting artifact found.", (), (), ())

    assert render.subgraph_picture(replaced) == ""
    assert render.subgraph_picture(guarded(TRACE)).startswith("<svg")
