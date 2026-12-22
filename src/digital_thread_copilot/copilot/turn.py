"""Tool calls of one turn, and the check of where their identifiers come from (version 3, plan step V3-AGENT).

A model may ask for several tools in one step, before it reads any result. In the measured runs of version 2,
`qwen3:8b` then invented the arguments of the second call: `trace` of a model element together with
`coverage_matrix` on GPCA-R01 and GPCA-R02, the identifiers of the format examples, instead of the requirements
that `trace` was about to return (question H09, 3 runs of 3). Such a call succeeds, so nothing told the model.

`TurnTools` refuses a call of a reading tool that names an identifier found neither in the question nor in a
result of an earlier step; the error says so, and the model calls again with the results in hand. The prompt and
the tools do not change. The model signals each new step (`new_step`); without that signal, as in a replay, the
check is off.

`TurnTools` also replaces a result of a reading tool longer than `MAX_RESULT` characters by an error that gives
the counts of the result without its lists, and says how to narrow the call. On a thread of 1,008 requirements
`coverage_matrix` without identifiers returns about 321,000 characters: more than the context of a small model,
which would then answer from a cut text without knowing it.
"""

import json
import re
from collections.abc import Callable, Mapping
from typing import Any

from digital_thread_copilot.copilot.ports import ToolCall
from digital_thread_copilot.core.tools import TOOLS, ToolError

NOT_SEEN = (
    "call not run: {identifiers} not in the question nor in a result you have received. Read the results of your "
    "previous calls, then call {tool} again with the identifiers that they give."
)

MAX_RESULT = 24_000
"""Characters of the longest tool result given to the model, about 8,000 tokens at 3 characters per token: a third
of the context of 24,576 tokens of the measured local model. The longest listing of the grown pump case study
(60 requirements, `coverage_matrix` without identifiers) has 17,591."""

TOO_LONG = (
    "result not shown: {length} characters, more than the {limit} allowed. Its counts: {counts}. These counts are "
    "complete, the lists are missing. To read them, call {tool} again for fewer artifacts (identifiers or filters), "
    "or select only what the question needs with query_graph."
)

Identifiers = Callable[[str], tuple[str, ...]]
"""Identifiers cited in a text (`copilot.agent.cited_identifiers`)."""


class TurnTools:
    """Runs the tool calls of one turn and keeps them as evidence. Called by the model as `invoke`."""

    def __init__(
        self, question: str, run: Callable[[str, Mapping[str, Any]], Mapping[str, Any]], identifiers: Identifiers
    ) -> None:
        self.calls: list[ToolCall] = []
        self._run = run
        self._identifiers = identifiers
        self._question = question.upper()
        self._received: set[str] = set()
        """Identifiers of the question and of the results that the model has read."""
        self._pending: set[str] = set()
        """Identifiers of the results of the current step: the model has not read them yet."""
        self._steps = 0

    def new_step(self) -> None:
        """The model starts another step: it has read the results of the previous one."""
        self._steps += 1
        self._received |= self._pending
        self._pending = set()

    def __call__(self, name: str, arguments: Mapping[str, Any]) -> Mapping[str, Any]:
        plain = dict(arguments) if isinstance(arguments, Mapping) else arguments
        try:
            self._check(name, plain)
            result = self._run(name, arguments)
            _check_length(name, result)
        except ToolError as error:
            self.calls.append(ToolCall(name, plain, error=str(error)))
            return {"error": str(error)}
        self.calls.append(ToolCall(name, plain, result=result))
        self._pending |= set(self._identifiers(_text(result)))
        return result

    def _check(self, name: str, arguments: Any) -> None:
        if not self._steps or name not in TOOLS:  # a generation tool names the artifacts it proposes
            return
        unseen = [i for i in self._identifiers(_text(arguments)) if i not in self._received and not self._asked(i)]
        if unseen:
            verb = "is" if len(unseen) == 1 else "are"
            raise ToolError(NOT_SEEN.format(identifiers=f"{', '.join(unseen)} {verb}", tool=name))

    def _asked(self, identifier: str) -> bool:
        """The question names the identifier, whole or without the prefix of its case study (`R05`)."""
        short = re.escape(identifier.partition("-")[2])
        whole = re.escape(identifier)
        return re.search(rf"(?<![\w-])(?:{whole}|{short})(?![\w-])", self._question) is not None


def _check_length(name: str, result: Mapping[str, Any]) -> None:
    length = len(_text(result))
    if name in TOOLS and length > MAX_RESULT:
        counts = {key: value for key, value in result.items() if key == "totals" or isinstance(value, int)}
        raise ToolError(
            TOO_LONG.format(length=length, limit=MAX_RESULT, counts=_text(counts) if counts else "none", tool=name)
        )


def _text(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, default=str)
