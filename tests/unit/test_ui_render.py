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


def test_answer_text_lists_the_cited_artifacts():
    text = render.answer_text(accepted())

    assert text.startswith("GPCA-ME09 satisfies GPCA-R03.")
    assert "**Cited artifacts:** `GPCA-ME09`, `GPCA-R03`" in text
    assert "Guardrail" not in text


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
    assert "Cited artifacts" not in text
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
