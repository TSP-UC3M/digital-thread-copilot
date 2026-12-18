"""Record the replay of every demonstration question and reference question with a live model (plan step X14).

    DTC_LLM_MODE=live DTC_MODEL=... DTC_MODEL_DIGEST=... [DTC_BASE_URL=...] python scripts/record_replays.py FOLDER
    ... python scripts/record_replays.py FOLDER --only S1 Q07     record only these questions again
    ... python scripts/record_replays.py FOLDER --profile copilot --only S1 S2 S3 S4 S5

FOLDER is the folder of the model's recordings: tests/fixtures/replay/ for the development model, or
tests/fixtures/replay/<model>/ for another model (plan step K4), for example tests/fixtures/replay/qwen2.5-7b/.

Questions: the demonstration scenario (tests/fixtures/copilot/smoke-questions.yaml, S1 to S5, written as
smoke-<id>.json as tests/functional/test_copilot_smoke.py does) and the 20 frozen reference questions of the
evaluation (eval/questions.yaml, written as question-<id>.json). The held-out questions are never recorded: their
answers are only measured. The architecture proposal of step H5 keeps its own recording, written by
tests/functional/test_copilot_architecture_proposal.py with DTC_RECORD=1.

With `--profile copilot` the questions are asked to the agent of the web chat (the profile `copilot` of
`copilot.proposals` on data/gpca, more tools than the agent without a profile) and written as
<name>.copilot.json next to the recordings of the agent without a profile: the replay picks the recording whose
fingerprint matches the agent that asks (plan step R2-REC).

Each question is asked in a new session through the agent and the guardrail, at most 3 times (rule of version 1,
decision T7-Q25). An attempt is kept when the guardrail accepts the answer at the first turn, the answer calls at
least one tool, cites every required identifier, cites nothing outside the required, acceptable and question
identifiers, and every cited identifier is in the tool results (the checks of tests/functional/
test_copilot_replay_all.py). The first kept attempt is written as returned by the model, never edited; a
question with no kept attempt after 3 is not written and is listed at the end. A failed attempt never deletes an
older recording of the question: delete it by hand if it must go.

Exit code 0 when every selected question was written, 1 when one at least was not, 2 for a configuration error
(DTC_LLM_MODE is not live, unknown question identifier).
"""

import argparse
import asyncio
import json
import os
import sys
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from typing import Any

import yaml

from digital_thread_copilot.__main__ import case_study_repository
from digital_thread_copilot.copilot.agent import NO_SUPPORTING_ARTIFACT, Agent, cited_identifiers
from digital_thread_copilot.copilot.guardrail import GuardedAnswer, Guardrail
from digital_thread_copilot.llm import model_from_environment
from digital_thread_copilot.llm.replay import recording_of, save

PROFILES = ("copilot",)
"""Profiles that can be recorded besides the agent without a profile (`--profile`)."""

ROOT = Path(__file__).resolve().parents[1]
CASE_STUDY = ROOT / "data" / "gpca"
SCENARIO = ROOT / "tests" / "fixtures" / "copilot" / "smoke-questions.yaml"
REFERENCE = ROOT / "eval" / "questions.yaml"
ATTEMPTS = 3
"""At most 3 attempts per question (rule of version 1, decision T7-Q25)."""


@dataclass(frozen=True)
class Question:
    """A question to record, with the identifiers its answer must or may cite and the name of its recording."""

    id: str
    text: str
    required: frozenset[str]
    acceptable: frozenset[str]
    file: str


def questions(scenario: Path = SCENARIO, reference: Path = REFERENCE) -> list[Question]:
    """The demonstration questions, then the reference questions, in the order of their files."""
    found = []
    for path, prefix in ((scenario, "smoke"), (reference, "question")):
        for item in yaml.safe_load(path.read_text(encoding="utf-8"))["questions"]:
            found.append(
                Question(
                    str(item["id"]),
                    str(item["text"]),
                    frozenset(item["required"]),
                    frozenset(item.get("acceptable", [])),
                    f"{prefix}-{item['id']}.json",
                )
            )
    return found


def problems(question: Question, answer: GuardedAnswer) -> list[str]:
    """Why an answer cannot be kept as the recording of the question; empty when it can."""
    found = []
    if answer.rejections or len(answer.turns) != 1:
        found.append("the guardrail did not accept the answer at the first turn")
    raw = answer.turns[0]
    if not raw.tool_calls:
        found.append("no tool call")
    cited = set(raw.cited)
    if not cited and raw.text != NO_SUPPORTING_ARTIFACT:
        found.append("no identifier cited")
    missing = question.required - cited
    if missing:
        found.append(f"missing: {', '.join(sorted(missing))}")
    allowed = question.required | question.acceptable | set(cited_identifiers(question.text))
    unexpected = cited - allowed
    if unexpected:
        found.append(f"not expected: {', '.join(sorted(unexpected))}")
    evidence = json.dumps([call.result for call in raw.tool_calls if call.result is not None])
    absent = sorted(identifier for identifier in cited if identifier not in evidence)
    if absent:
        found.append(f"not in the tool results: {', '.join(absent)}")
    return found


def metadata(model: Any, env: Mapping[str, str], attempt: int) -> dict[str, str]:
    """Provenance of a recording, the fields of tests/functional/test_copilot_smoke.py plus the attempt."""
    try:
        sdk = f"github-copilot-sdk {version('github-copilot-sdk')}"
    except PackageNotFoundError:
        sdk = "github-copilot-sdk not installed"
    served = getattr(model, "served_models", ())
    return {
        "model": ", ".join(served) or env["DTC_MODEL"],
        "requested_model": env["DTC_MODEL"],
        "model_digest": env.get("DTC_MODEL_DIGEST", "not given"),
        "provider": env.get("DTC_BASE_URL", "GitHub Copilot login"),
        "reasoning_effort": env.get("DTC_REASONING_EFFORT", "default"),
        "sdk": sdk,
        "attempt": f"{attempt} of at most {ATTEMPTS}",
    }


def file_name(question: Question, profile: str | None = None) -> str:
    """Name of the recording: `smoke-S1.json`, or `smoke-S1.copilot.json` for the profile `copilot`."""
    return question.file if profile is None else question.file.replace(".json", f".{profile}.json")


def agent_profile(profile: str | None, case_study: Path = CASE_STUDY) -> Any:
    """The profile given to the agent: None, or the profile `copilot` of the web chat on the case study."""
    if profile is None:
        return None
    if profile not in PROFILES:
        raise ValueError(f"unknown profile {profile!r}")
    from digital_thread_copilot.copilot.proposals import copilot_profile

    return copilot_profile(case_study)


def record(
    question: Question,
    folder: Path,
    *,
    new_model: Callable[[], Any],
    repository: Any,
    env: Mapping[str, str],
    log: Callable[[str], None] = print,
    profile: str | None = None,
) -> bool:
    """Ask the question at most 3 times and write the first kept attempt; True when it was written."""
    path = folder / file_name(question, profile)
    for attempt in range(1, ATTEMPTS + 1):
        model = new_model()
        agent = Agent(repository, model, profile=agent_profile(profile))
        try:
            answer = asyncio.run(Guardrail(agent.answer).answer(question.text))
        except Exception as error:  # a failed turn of the live model is a failed attempt
            log(f"{question.id} attempt {attempt}: {type(error).__name__}: {error}")
            continue
        found = problems(question, answer)
        if found:
            log(f"{question.id} attempt {attempt}: not kept ({'; '.join(found)})")
            continue
        recording = recording_of(answer.turns[0], agent.system_message, agent.tools, metadata(model, env, attempt))
        save(recording, path)
        log(f"{question.id} attempt {attempt}: written to {path}")
        return True
    return False


def main(argv: Sequence[str] | None = None, environ: Mapping[str, str] | None = None, new_model=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("folder", type=Path, help="folder of the model's recordings, created if needed")
    parser.add_argument("--only", nargs="+", metavar="ID", help="record only these questions (S1, Q07, ...)")
    parser.add_argument("--profile", choices=PROFILES, help="record the agent of the web chat (<name>.copilot.json)")
    args = parser.parse_args(argv)
    env = os.environ if environ is None else environ
    if new_model is None:
        if env.get("DTC_LLM_MODE") != "live" or not env.get("DTC_MODEL"):
            print("error: set DTC_LLM_MODE=live and DTC_MODEL (see the docstring)", file=sys.stderr)
            return 2

        def new_model():
            return model_from_environment(env)

    selected = questions()
    if args.only:
        unknown = sorted(set(args.only) - {q.id for q in selected})
        if unknown:
            print(f"error: unknown question {', '.join(unknown)}", file=sys.stderr)
            return 2
        selected = [q for q in selected if q.id in args.only]
    args.folder.mkdir(parents=True, exist_ok=True)
    repository = case_study_repository()  # computed results, test cases run on the reference model (T7-A)
    failed = [
        q.id
        for q in selected
        if not record(q, args.folder, new_model=new_model, repository=repository, env=env, profile=args.profile)
    ]
    print(f"{len(selected) - len(failed)}/{len(selected)} questions written to {args.folder}")
    if failed:
        print(f"not written after {ATTEMPTS} attempts: {', '.join(failed)}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
