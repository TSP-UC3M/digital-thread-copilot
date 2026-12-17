"""Presentation of an answer in the web chat (plan step H8, FR-UI-01): no Chainlit, no server."""

import json

from digital_thread_copilot.copilot.guardrail import GuardedAnswer, Rejection
from digital_thread_copilot.copilot.ports import Answer, ToolCall
from digital_thread_copilot.ui import render

QUESTION = "Component GPCA-ME09: which requirements is it responsible for?"
LOOKUP = ToolCall("get_artifact", {"id": "GPCA-ME09"}, {"id": "GPCA-ME09", "satisfies": ["GPCA-R03"]})
REFUSED = ToolCall("get_artifact", {"id": "GPCA-X1"}, None, "unknown identifier GPCA-X1")


def accepted() -> GuardedAnswer:
    turn = Answer(QUESTION, "GPCA-ME09 satisfies GPCA-R03.", ("GPCA-ME09", "GPCA-R03"), (LOOKUP, REFUSED))
    return GuardedAnswer(QUESTION, turn.text, turn.cited, (turn,), ())


def test_tool_steps_show_every_call_in_order_with_its_result_or_error():
    steps = render.tool_steps(accepted())

    assert [step.name for step in steps] == ["get_artifact", "get_artifact"]
    assert json.loads(steps[0].input) == {"id": "GPCA-ME09"}
    assert json.loads(steps[0].output)["satisfies"] == ["GPCA-R03"]
    assert not steps[0].is_error and steps[0].language == "json"
    assert steps[1].output == "unknown identifier GPCA-X1"
    assert steps[1].is_error and steps[1].language == "text"


def test_answer_text_lists_the_cited_artifacts_linked_to_their_section():
    text = render.answer_text(accepted())

    me09, r03 = render.artifact_url("GPCA-ME09"), render.artifact_url("GPCA-R03")
    assert text.startswith(f"[GPCA-ME09]({me09}) satisfies [GPCA-R03]({r03}).")
    assert f"**Cited artifacts:** [`GPCA-ME09`]({me09}), [`GPCA-R03`]({r03})" in text
    assert "Guardrail" not in text
    assert "Trace" not in text, "get_artifact returns no link: no trace is written"


def test_artifact_url_is_the_section_of_the_identifier_on_the_published_page():
    assert render.artifact_url("GPCA-T06-RES") == (
        "https://tsp-uc3m.github.io/digital-thread-copilot/case-study/#gpca-t06-res"
    )


def test_linked_keeps_bold_and_code_and_never_links_twice():
    text = render.linked("**GPCA-ME09** and `GPCA-T06-RES`, not GPCA-X1 nor XGPCA-R01.")

    assert text == (
        f"**[GPCA-ME09]({render.artifact_url('GPCA-ME09')})** and "
        f"[`GPCA-T06-RES`]({render.artifact_url('GPCA-T06-RES')}), not GPCA-X1 nor XGPCA-R01."
    )
    assert render.linked(text) == text


def test_linked_leaves_longer_code_spans_and_code_blocks_as_they_are():
    text = "Call `trace GPCA-R03`:\n\n```\nGPCA-R06\n```\n\nthen GPCA-R07."

    assert render.linked(text) == (
        f"Call `trace GPCA-R03`:\n\n```\nGPCA-R06\n```\n\nthen [GPCA-R07]({render.artifact_url('GPCA-R07')})."
    )


def test_step_titles_say_what_each_tool_was_asked_and_what_it_found():
    calls = (
        ToolCall("trace", {"id": "GPCA-ME09"}, {"artifact": {}, "links": [{}, {}, {}]}),
        ToolCall("impact", {"id": "GPCA-ME04"}, {"model_elements": ["a"], "requirements": [], "test_cases": [1, 2]}),
        ToolCall("test_results", {"id": "GPCA-R05"}, {"results": [{"status": "not-run"}, {"status": "passed"}]}),
        ToolCall("test_results", {"id": "GPCA-R12"}, {"results": []}),
        ToolCall("coverage_gaps", {}, {"requirements": [{}, {}]}),
        ToolCall("search", {"query": "bolus"}, {"results": [{}]}),
        ToolCall("trace", {"id": "GPCA-X1"}, None, "no artifact"),
    )
    turn = Answer(QUESTION, "No supporting artifact found.", (), calls)
    steps = render.tool_steps(GuardedAnswer(QUESTION, turn.text, (), (turn,), ()))

    assert [step.summary for step in steps] == [
        "trace GPCA-ME09: 3 linked artifacts",
        "impact GPCA-ME04: 1 model element, 0 requirements, 2 test cases affected",
        "test_results GPCA-R05: 2 test cases (1 not-run, 1 passed)",
        "test_results GPCA-R12: 0 test cases",
        "coverage_gaps: 2 requirements without test case",
        'search "bolus": 1 matching artifact',
        "trace GPCA-X1: refused",
    ]


def test_an_impact_list_left_out_of_the_result_is_not_counted_as_zero():
    calls = (
        ToolCall("impact", {"id": "GPCA-ME04", "kinds": ["model_element"]}, {"changed": {}, "model_elements": []}),
        ToolCall(
            "impact",
            {"id": "GPCA-R05", "kinds": ["requirement", "test_case"]},
            {"changed": {}, "requirements": ["a", "b"], "test_cases": ["c"]},
        ),
        ToolCall("impact", {"id": "GPCA-R05", "kinds": ["test_case"]}, {"changed": {}, "test_cases": []}),
        ToolCall("impact", {"id": "GPCA-ME04"}, {"changed": {}}),
    )
    turn = Answer(QUESTION, "No supporting artifact found.", (), calls)
    steps = render.tool_steps(GuardedAnswer(QUESTION, turn.text, (), (turn,), ()))

    assert [step.summary for step in steps] == [
        "impact GPCA-ME04: 0 model elements affected",
        "impact GPCA-R05: 2 requirements, 1 test case affected",
        "impact GPCA-R05: 0 test cases affected",
        "impact GPCA-ME04: no affected list asked for",
    ]


def test_answer_text_writes_the_trace_returned_by_the_tools():
    question = "Which test case verifies GPCA-R05, and what is its last recorded result?"
    result = {
        "artifact": {"id": "GPCA-R05", "kind": "requirement"},
        "mode": "recorded",
        "results": [
            {
                "test_case": "GPCA-T06",
                "title": "Bolus",
                "verifies": ["GPCA-R05"],
                "result": "GPCA-T06-RES",
                "status": "not-run",
                "reason": "no executable model",
            }
        ],
    }
    turn = Answer(
        question,
        "GPCA-T06 verifies GPCA-R05.",
        ("GPCA-T06", "GPCA-R05"),
        (ToolCall("test_results", {"id": "GPCA-R05"}, result),),
    )
    text = render.answer_text(GuardedAnswer(question, turn.text, turn.cited, (turn,), ()))

    assert "**Trace** (links returned by the tools):" in text
    assert render.trace_lines(GuardedAnswer(question, turn.text, turn.cited, (turn,), ())) == [
        "GPCA-R05 -verified by-> GPCA-T06 -result-> GPCA-T06-RES (not-run)"
    ]
    assert f"- [GPCA-R05]({render.artifact_url('GPCA-R05')}) -verified by-> " in text


def test_a_retried_answer_numbers_the_tries_and_says_what_the_guardrail_did():
    first = Answer(QUESTION, "GPCA-R99 is concerned.", ("GPCA-R99",), (LOOKUP,))
    second = Answer(QUESTION, "GPCA-ME09 satisfies GPCA-R03.", ("GPCA-ME09", "GPCA-R03"), (LOOKUP,))
    rejection = Rejection("no tool returned GPCA-R99 in this turn.", ("GPCA-R99",))
    answer = GuardedAnswer(QUESTION, second.text, second.cited, (first, second), (rejection,))

    assert [step.name for step in render.tool_steps(answer)] == ["get_artifact (try 1)", "get_artifact (try 2)"]
    text = render.answer_text(answer)
    assert "Guardrail: asked the model once more (no tool returned GPCA-R99 in this turn.)" in text


def test_a_replaced_answer_is_the_fixed_reply_without_cited_artifacts():
    turn = Answer(QUESTION, "It depends.", (), ())
    rejection = Rejection("the answer cites no artifact identifier.")
    answer = GuardedAnswer(QUESTION, "No supporting artifact found.", (), (turn,), (rejection,))

    text = render.answer_text(answer)
    assert text.startswith("No supporting artifact found.")
    assert "Cited artifacts" not in text and "Trace" not in text
    assert "replaced the answer by the fixed reply" in text


def test_error_text_points_to_the_suggested_questions_for_a_missing_recording():
    missing = render.error_text(LookupError("no recording for the question 'x' in /srv/app/tests/fixtures/replay"))

    assert "suggested questions" in missing
    assert "/srv/app" not in missing, "a path of the server is not shown in the chat"


def test_error_text_of_another_failure_names_its_kind_and_points_to_the_log():
    text = render.error_text(TimeoutError("model at http://10.0.0.5:11434 did not answer"))

    assert "TimeoutError" in text and "log" in text
    assert "10.0.0.5" not in text
    assert "suggested questions" not in text


def test_a_long_suggested_question_is_cut_at_a_word_on_its_button():
    short = "Is requirement GPCA-R12 verified by any test case?"
    long = "What does a change of requirement GPCA-R03 affect? List the model elements and the test cases."

    assert render.starter_label(short) == short
    label = render.starter_label(long)
    assert label.endswith("...") and len(label) <= render.STARTER_LENGTH
    assert long.startswith(label[:-3])
