"""Subgraph of an answer (plan steps H8, H9): the artifacts and links returned by the tools, and their chains.

Tool results are written by hand in the shape of the output schemas of `core.tools`, on a small graph.
"""

from digital_thread_copilot.copilot.guardrail import GuardedAnswer, Rejection
from digital_thread_copilot.copilot.ports import Answer, ToolCall
from digital_thread_copilot.ui import render, subgraph
from digital_thread_copilot.ui.subgraph import Edge

QUESTION = "What is the trace of GPCA-ME09?"
TRACE = ToolCall(
    "trace",
    {"id": "GPCA-ME09"},
    {
        "artifact": {"id": "GPCA-ME09", "kind": "model_element", "title": "FlowSensor", "text": ""},
        "links": [
            {
                "relation": "depends-on",
                "direction": "incoming",
                "id": "GPCA-ME03",
                "kind": "model_element",
                "title": "IC",
            },
            {
                "relation": "satisfies",
                "direction": "outgoing",
                "id": "GPCA-R03",
                "kind": "requirement",
                "title": "Basal",
            },
            {
                "relation": "satisfies",
                "direction": "outgoing",
                "id": "GPCA-R06",
                "kind": "requirement",
                "title": "Over",
            },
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
            },
            {
                "test_case": "GPCA-T09",
                "title": "Other",
                "verifies": ["GPCA-R03"],
                "result": None,
                "status": "no-result",
                "reason": "",
            },
        ],
    },
)
IMPACT = ToolCall(
    "impact",
    {"id": "GPCA-ME04"},
    {
        "changed": {"id": "GPCA-ME04", "kind": "model_element"},
        "model_elements": [],
        "requirements": ["GPCA-R04", "GPCA-R05"],
        "test_cases": ["GPCA-T05"],
    },
)


def guarded(*calls: ToolCall, cited: tuple[str, ...] = ()) -> GuardedAnswer:
    turn = Answer(QUESTION, "text", cited, calls)
    return GuardedAnswer(QUESTION, turn.text, cited, (turn,), ())


def test_trace_links_keep_the_direction_of_the_graph_and_the_kinds_of_the_tool():
    graph = subgraph.subgraph(guarded(TRACE))

    assert set(graph.edges) == {
        Edge("GPCA-ME03", "depends-on", "GPCA-ME09"),
        Edge("GPCA-ME09", "satisfies", "GPCA-R03"),
        Edge("GPCA-ME09", "satisfies", "GPCA-R06"),
    }
    assert graph.node("GPCA-ME09").kind == "model_element" and graph.node("GPCA-ME09").title == "FlowSensor"
    assert graph.focus == ("GPCA-ME09",)


def test_chains_go_from_model_element_to_requirement_to_test_case_to_result():
    graph = subgraph.subgraph(guarded(TRACE, RESULTS))
    lines = render.trace_lines(guarded(TRACE, RESULTS))

    assert graph.node("GPCA-T03-RES").status == "passed"
    assert graph.node("GPCA-T09").status == "no-result" and graph.node("GPCA-T03").status == ""
    assert lines == [
        "GPCA-ME03 -depends on-> GPCA-ME09 -satisfies-> GPCA-R03 -verified by-> GPCA-T03"
        " -result-> GPCA-T03-RES (passed)",
        "GPCA-ME03 -depends on-> GPCA-ME09 -satisfies-> GPCA-R03 -verified by-> GPCA-T09 (no-result)",
        "GPCA-ME03 -depends on-> GPCA-ME09 -satisfies-> GPCA-R06",
    ]


def test_links_of_one_artifact_with_the_same_words_are_joined():
    single = ToolCall("trace", TRACE.arguments, {**TRACE.result, "links": TRACE.result["links"][1:]})

    assert render.trace_lines(guarded(single)) == ["GPCA-ME09 -satisfies-> GPCA-R03, GPCA-R06"]


def test_impact_is_drawn_from_the_changed_artifact_without_inventing_paths():
    graph = subgraph.subgraph(guarded(IMPACT))

    assert {edge.relation for edge in graph.edges} == {subgraph.AFFECTS}
    assert {edge.source for edge in graph.edges} == {"GPCA-ME04"}
    assert render.trace_lines(guarded(IMPACT)) == ["GPCA-ME04 -affects-> GPCA-R04, GPCA-R05, GPCA-T05"]


def test_coverage_gaps_and_search_add_artifacts_and_only_the_cited_hits():
    gaps = ToolCall(
        "coverage_gaps",
        {"satisfied_by": "GPCA-ME05"},
        {"satisfied_by": "GPCA-ME05", "requirements": [{"id": "GPCA-R12", "title": "Alarm"}]},
    )
    search = ToolCall(
        "search",
        {"query": "alarm"},
        {
            "query": "alarm",
            "results": [
                {"id": "GPCA-R08", "kind": "requirement", "title": "A", "text": "", "score": 2},
                {"id": "GPCA-R09", "kind": "requirement", "title": "B", "text": "", "score": 1},
            ],
        },
    )
    graph = subgraph.subgraph(guarded(gaps, search, cited=("GPCA-R12", "GPCA-R08")))

    assert [node.id for node in graph.nodes] == ["GPCA-ME05", "GPCA-R12", "GPCA-R08"]
    assert graph.edges == (Edge("GPCA-ME05", "satisfies", "GPCA-R12"),)
    assert graph.focus == ("GPCA-ME05",)


def test_refused_calls_rejected_turns_and_a_replaced_answer_give_nothing():
    refused = ToolCall("trace", {"id": "GPCA-X1"}, None, "no artifact")
    first = Answer(QUESTION, "GPCA-R99", ("GPCA-R99",), (IMPACT,))
    second = Answer(QUESTION, "text", (), (TRACE, refused))
    retried = GuardedAnswer(QUESTION, second.text, (), (first, second), (Rejection("no tool returned GPCA-R99."),))
    replaced = GuardedAnswer(QUESTION, "No supporting artifact found.", (), (first,), (Rejection("r"),))

    assert "GPCA-ME04" not in {node.id for node in subgraph.subgraph(retried).nodes}, "evidence of the accepted turn"
    assert "GPCA-X1" not in {node.id for node in subgraph.subgraph(retried).nodes}
    assert subgraph.subgraph(replaced).nodes == ()
    assert render.trace_lines(replaced) == []


def test_kind_of_an_identifier_without_kind_in_the_result():
    assert [subgraph.kind_of(i) for i in ("GPCA-ME01", "GPCA-R01", "GPCA-T01", "GPCA-T01-RES", "X-1")] == [
        "model_element",
        "requirement",
        "test_case",
        "test_result",
        "artifact",
    ]


def test_a_cycle_ends_the_path_keeps_every_link_and_many_chains_are_counted():
    cycle = ToolCall(
        "trace",
        {"id": "GPCA-ME01"},
        {
            "artifact": {"id": "GPCA-ME01", "kind": "model_element", "title": "", "text": ""},
            "links": [
                {
                    "relation": "depends-on",
                    "direction": "outgoing",
                    "id": "GPCA-ME02",
                    "kind": "model_element",
                    "title": "",
                },
                {
                    "relation": "depends-on",
                    "direction": "incoming",
                    "id": "GPCA-ME02",
                    "kind": "model_element",
                    "title": "",
                },
            ],
        },
    )
    assert render.trace_lines(guarded(cycle)) == [
        "GPCA-ME01 -depends on-> GPCA-ME02",
        "GPCA-ME02 -depends on-> GPCA-ME01",
    ], "the link that closes the cycle is written too"

    links = [
        {
            "relation": "depends-on",
            "direction": "incoming",
            "id": f"GPCA-ME{n:02}",
            "kind": "model_element",
            "title": "",
        }
        for n in range(10, 25)
    ]
    wide = ToolCall(
        "trace",
        {"id": "GPCA-R01"},
        {"artifact": {"id": "GPCA-R01", "kind": "requirement", "title": "", "text": ""}, "links": links},
    )
    lines = render.trace_lines(guarded(wide))
    assert len(lines) == render.MAX_CHAINS + 1 and lines[-1] == "and 3 more chains in the tool steps"


def test_a_fixed_reply_of_the_model_itself_gives_no_trace():
    turn = Answer(QUESTION, "No supporting artifact found.", (), (TRACE,))
    fixed = GuardedAnswer(QUESTION, turn.text, (), (turn,), ())

    assert not fixed.replaced, "the guardrail accepts the fixed reply of the model as is"
    assert subgraph.subgraph(fixed).nodes == ()
    assert render.trace_lines(fixed) == []


def test_impact_is_never_continued_by_other_links_and_every_link_is_written():
    impact = ToolCall(
        "impact",
        {"id": "GPCA-ME09"},
        {
            "changed": {"id": "GPCA-ME09", "kind": "model_element"},
            "model_elements": ["GPCA-ME05"],
            "requirements": ["GPCA-R12"],
            "test_cases": [],
        },
    )
    trace = ToolCall(
        "trace",
        {"id": "GPCA-ME05"},
        {
            "artifact": {"id": "GPCA-ME05", "kind": "model_element", "title": "AlarmManager", "text": ""},
            "links": [
                {
                    "relation": "depends-on",
                    "direction": "outgoing",
                    "id": "GPCA-ME09",
                    "kind": "model_element",
                    "title": "",
                },
                {
                    "relation": "satisfies",
                    "direction": "outgoing",
                    "id": "GPCA-R12",
                    "kind": "requirement",
                    "title": "",
                },
            ],
        },
    )

    assert render.trace_lines(guarded(impact, trace)) == [
        "GPCA-ME05 -depends on-> GPCA-ME09",
        "GPCA-ME05 -satisfies-> GPCA-R12",
        "GPCA-ME09 -affects-> GPCA-ME05, GPCA-R12",
    ]


def test_paths_that_differ_by_their_last_artifact_are_joined():
    graph = guarded(TRACE)

    assert render.trace_lines(graph) == ["GPCA-ME03 -depends on-> GPCA-ME09 -satisfies-> GPCA-R03, GPCA-R06"]
