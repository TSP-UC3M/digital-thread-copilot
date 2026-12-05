"""Chainlit handlers of the web chat (plan step H8, FR-UI-01, ADR-0007).

Importing this module registers the handlers with Chainlit. `configure` gives them the question callable built by
the composition root and the suggested questions; the handlers only call it and show the result.
"""

import logging
from collections.abc import Sequence

import chainlit as cl
from chainlit.config import config

from digital_thread_copilot.ui import render
from digital_thread_copilot.ui.render import Ask

LOGGER = logging.getLogger(__name__)

_ask: Ask | None = None
_starters: tuple[str, ...] = ()


def configure(ask: Ask, starters: Sequence[str] = ()) -> None:
    """Set the question callable (agent behind the guardrail) and the suggested questions."""
    global _ask, _starters
    _ask = ask
    _starters = tuple(starters)


@cl.set_starters
async def starters(user=None, language=None) -> list[cl.Starter]:
    """Suggested questions on an empty chat: the questions of the demonstration scenario."""
    return [cl.Starter(label=render.starter_label(question), message=question) for question in _starters]


@cl.on_message
async def on_message(message: cl.Message) -> None:
    """One question in; the tool calls as steps, then the answer with its trace, cited artifacts and subgraph."""
    if _ask is None:
        raise RuntimeError("the web chat is not configured: start it with `dtc serve`")
    try:
        answer = await _ask(message.content)
    except Exception as error:  # shown to the user; the details go to the log and the server keeps running
        LOGGER.exception("no answer to the question %r", message.content)
        await cl.ErrorMessage(content=render.error_text(error), author=config.ui.name).send()
        return
    for view in render.tool_steps(answer):
        async with cl.Step(name=view.summary or view.name, type="tool", language=view.language) as step:
            step.input = view.input
            step.output = view.output
            step.is_error = view.is_error
    drawing = render.subgraph_picture(answer)
    elements = (
        [
            cl.Image(
                name=render.PICTURE_NAME,
                content=drawing.encode("utf-8"),
                mime="image/svg+xml",
                display="inline",
                size="large",
            )
        ]
        if drawing
        else []
    )
    await cl.Message(content=render.answer_text(answer), elements=elements).send()
