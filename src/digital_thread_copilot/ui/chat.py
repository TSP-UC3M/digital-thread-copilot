"""Chainlit handlers of the web chat (plan step H8, FR-UI-01, FR-GRD-02, ADR-0007).

Importing this module registers the handlers with Chainlit. `configure` gives them the question callable built by
the composition root, the suggested questions and the workspace that drafts and writes proposals; the handlers only
call them and show the result. A proposal (a draft asked with `/draft`, or one returned by the agent) is shown, then
the engineer confirms or cancels it with two buttons; nothing is written without confirmation (decision H8-W2).
`/review` reviews a change with the profile `review` and shows its report (plan steps X4 and X18); it writes nothing.
"""

import asyncio
import logging
from collections.abc import Sequence

import chainlit as cl
from chainlit.config import config

from digital_thread_copilot.copilot.commands import Command
from digital_thread_copilot.ui import render
from digital_thread_copilot.ui.render import Ask, Workspace

LOGGER = logging.getLogger(__name__)

CONFIRM_TIMEOUT = 600
"""Seconds the chat waits for Confirm or Cancel; without an answer the proposal is cancelled."""

_ask: Ask | None = None
_starters: tuple[str, ...] = ()
_workspace: Workspace | None = None


def configure(ask: Ask, starters: Sequence[str] = (), workspace: Workspace | None = None) -> None:
    """Set the question callable (agent behind the guardrail), the suggested questions and the workspace."""
    global _ask, _starters, _workspace
    _ask = ask
    _starters = tuple(starters)
    _workspace = workspace


@cl.set_starters
async def starters(user=None, language=None) -> list[cl.Starter]:
    """Suggested questions on an empty chat: the questions of the demonstration scenario."""
    return [cl.Starter(label=render.starter_label(question), message=question) for question in _starters]


@cl.on_message
async def on_message(message: cl.Message) -> None:
    """A `/draft` request, an `/architecture` request, a `/review` request or one question in: the tool steps, the
    answer, then its proposals to confirm."""
    if _ask is None:
        raise RuntimeError("the web chat is not configured: start it with `dtc serve`")
    changed = render.review_request(message.content)
    if changed is not None:
        await review(changed)
        return
    requirement = render.draft_request(message.content)
    if requirement is not None:
        await draft(requirement)
        return
    ask, question = _ask, message.content
    request = render.architecture_request(message.content)
    if request is not None:  # the engineer chose the profile `generation` (plan step H5, decision H5-T)
        if _workspace is None:
            await cl.ErrorMessage(content=render.NO_WORKSPACE, author=config.ui.name).send()
            return
        ask, question = _workspace.ask_generation, request
    try:
        answer = await ask(question)
    except Exception as error:  # shown to the user; the details go to the log and the server keeps running
        LOGGER.exception("no answer to the question %r", message.content)
        await cl.ErrorMessage(content=render.error_text(error), author=config.ui.name).send()
        return
    await show_steps(answer)
    await cl.Message(content=render.answer_text(answer), elements=picture(answer)).send()
    for proposal in answer.proposals:
        await confirm(proposal)


async def show_steps(answer) -> None:
    """One step of the chat per tool call of the answer, with its input and its output or error."""
    for view in render.tool_steps(answer):
        async with cl.Step(name=view.summary or view.name, type="tool", language=view.language) as step:
            step.input = view.input
            step.output = view.output
            step.is_error = view.is_error


def picture(answer) -> list[cl.Image]:
    """The picture of the subgraph returned by the tools of the answer, if any (plan step H9)."""
    drawing = render.subgraph_picture(answer)
    if not drawing:
        return []
    content = drawing.encode("utf-8")
    return [cl.Image(name=render.PICTURE_NAME, content=content, mime="image/svg+xml", display="inline", size="large")]


async def review(changed: tuple[str, ...]) -> None:
    """Review the artifacts `changed`, or the changes of the working copy when none is named; nothing is written."""
    if _workspace is None:
        await cl.ErrorMessage(content=render.NO_WORKSPACE, author=config.ui.name).send()
        return
    try:
        if not changed:
            changes = await asyncio.to_thread(_workspace.review_changes)
            await cl.Message(content=render.working_copy_text(changes)).send()
            changed = changes.to_review
            if not changed:
                return
        answer = await _workspace.ask_review(changed)
    except Exception as error:  # shown to the user; the details go to the log and the server keeps running
        LOGGER.exception("no review of %s", ", ".join(changed) or "the working copy")
        await cl.ErrorMessage(content=render.review_error_text(error), author=config.ui.name).send()
        return
    await show_steps(answer)
    await cl.Message(content=render.review_text(answer), elements=picture(answer)).send()


async def draft(requirement: str) -> None:
    """Draft a test case for `requirement` (tool `draft_test_case`, no model) and ask to confirm it."""
    if _workspace is None:
        await cl.ErrorMessage(content=render.NO_WORKSPACE, author=config.ui.name).send()
        return
    try:
        proposal = _workspace.draft(requirement)
    except Exception as error:  # an invalid or useless draft is explained; nothing is proposed
        LOGGER.exception("no draft for %s", requirement)
        await cl.ErrorMessage(content=render.draft_error_text(requirement, error), author=config.ui.name).send()
        return
    await confirm(proposal)


async def confirm(proposal: Command) -> None:
    """Show the proposal, ask Confirm or Cancel, then let the workspace write it or not (FR-GRD-02)."""
    if _workspace is None:
        await cl.ErrorMessage(content=render.NO_WORKSPACE, author=config.ui.name).send()
        return
    await cl.Message(content=render.proposal_text(proposal)).send()
    choice = await cl.AskActionMessage(
        content=render.confirm_question(proposal),
        actions=[
            cl.Action(name=render.CONFIRM, payload={"choice": render.CONFIRM}, label="Confirm"),
            cl.Action(name=render.CANCEL, payload={"choice": render.CANCEL}, label="Cancel"),
        ],
        timeout=CONFIRM_TIMEOUT,
    ).send()
    confirmed = bool(choice) and choice.get("payload", {}).get("choice") == render.CONFIRM
    try:
        written = await asyncio.to_thread(_workspace.decide, proposal, confirmed)
    except Exception as error:  # the write was refused (for example the file changed since the draft)
        LOGGER.exception("proposal %s not written", proposal.artifact)
        await cl.ErrorMessage(content=render.write_error_text(proposal, error), author=config.ui.name).send()
        return
    await cl.Message(content=render.decision_text(proposal, written)).send()
