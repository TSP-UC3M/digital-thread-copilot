"""Size meter of the thread given to configuration R2 (version 2, plan step B1).

For each case study folder, prints the characters of the system message of R2 (the text of every artifact, as
eval/run.py builds it), an estimate of its tokens, its share of the context of the model, and what the harness
would keep of it when it does not fit (decision DP-B2 (a)). With an Ollama server (`--base-url`, or the setting
`DTC_BASE_URL`), it also counts the tokens exactly with the model of the runs: the text is sent in pieces shorter
than the context (one call each, one output token), every piece after a line of its own whose count is taken
apart and subtracted, so that the cache of the server cannot hide part of a piece. The measured characters per
token can then be given to `eval/run.py --r2-chars-per-token`.

    python scripts/thread_size.py                                  # data/gpca and data/gpca-xl, estimate only
    python scripts/thread_size.py --case-study data/gpca-xl --base-url http://localhost:11434/v1
"""

import argparse
import importlib.util
import json
import os
import sys
import urllib.request
import uuid
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
ESTIMATE_CHARS_PER_TOKEN = 3.5
"""Characters per token of the text of data/gpca at v1.0.0 (26,734 characters plus instructions: 7,540 tokens)."""
PIECE_CHARS = 40000
"""Largest piece sent to the server for an exact count (well below 24,576 tokens at 2 characters per token)."""
MODEL = "qwen3-8b-ctx24k"

Fetch = Callable[[str, Mapping[str, Any]], Mapping[str, Any]]


def _harness():
    spec = importlib.util.spec_from_file_location("eval_run", ROOT / "eval" / "run.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def post_json(url: str, body: Mapping[str, Any]) -> Mapping[str, Any]:
    request = urllib.request.Request(
        url, data=json.dumps(body).encode("utf-8"), headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(request, timeout=600) as response:  # noqa: S310 (local server given by the user)
        return json.loads(response.read().decode("utf-8"))


def pieces(text: str, size: int = PIECE_CHARS) -> list[str]:
    """The text in pieces of at most `size` characters, cut at the end of a line when there is one."""
    result = []
    while len(text) > size:
        end = text.rfind("\n", 0, size) + 1 or size
        result.append(text[:end])
        text = text[end:]
    return [*result, text] if text else result


def exact_tokens(text: str, base_url: str, model: str, fetch: Fetch = post_json) -> int:
    """Tokens of `text` for `model`, counted by the Ollama server (native API, raw prompt)."""
    server = base_url.rstrip("/").removesuffix("/v1")

    def count(prompt: str) -> int:
        body = {"model": model, "prompt": prompt, "raw": True, "stream": False, "options": {"num_predict": 1}}
        return int(fetch(f"{server}/api/generate", body)["prompt_eval_count"])

    total = 0
    for piece in pieces(text):
        marker = f"piece {uuid.uuid4().hex}\n"
        total += count(marker + piece) - count(f"piece {uuid.uuid4().hex}\n")
    return total


def measure(
    case_study: str,
    context: int,
    chars_per_token: float,
    base_url: str | None,
    model: str,
    fetch: Fetch = post_json,
) -> dict[str, Any]:
    run = _harness()
    message, _ = run.r2_text(ROOT, case_study)
    budget = run.r2_budget(context, chars_per_token)
    _, cut = run.r2_text(ROOT, case_study, budget)
    result: dict[str, Any] = {
        "case_study": case_study,
        "characters": len(message),
        "estimated_tokens": round(len(message) / ESTIMATE_CHARS_PER_TOKEN),
        "context": context,
        "kept_characters": cut["message_chars"],
        "cut": cut["cut"],
        "budget_characters": budget,
        "tokens": None,
    }
    if base_url:
        tokens = exact_tokens(message, base_url, model, fetch)
        result["tokens"] = tokens
        result["chars_per_token"] = round(len(message) / tokens, 3) if tokens else None
    return result


def report(result: Mapping[str, Any], chars_per_token: float) -> str:
    context = result["context"]
    lines = [
        f"{result['case_study']}: system message of R2 {result['characters']:,} characters",
        f"  estimated tokens ({ESTIMATE_CHARS_PER_TOKEN} characters per token): {result['estimated_tokens']:,}, "
        f"{result['estimated_tokens'] / context:.2f} times the context of {context:,} tokens",
    ]
    if result["tokens"] is not None:
        lines.append(
            f"  tokens counted by the server: {result['tokens']:,}, {result['tokens'] / context:.2f} times the "
            f"context; {result['chars_per_token']} characters per token"
        )
    else:
        lines.append("  tokens counted by the server: not measured (no --base-url)")
    if result["cut"]:
        lines.append(
            f"  the harness keeps {result['kept_characters']:,} characters "
            f"({result['kept_characters'] / result['characters']:.1%}) at {chars_per_token} characters per token"
        )
    else:
        lines.append(f"  fits: no cut at {chars_per_token} characters per token")
    return "\n".join(lines)


def main(argv: Sequence[str] | None = None, fetch: Fetch = post_json, environ: Mapping[str, str] | None = None) -> int:
    run = _harness()
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--case-study", action="append", help="folder of a case study (repeatable)")
    parser.add_argument("--context", type=int, default=run.EXPECTED_CONTEXT, help="context of the model (tokens)")
    parser.add_argument("--chars-per-token", type=float, default=run.R2_CHARS_PER_TOKEN, help="value of the cut")
    parser.add_argument("--base-url", help="Ollama server for an exact count (default: DTC_BASE_URL)")
    parser.add_argument("--model", default=MODEL, help=f"model of the count (default {MODEL})")
    parser.add_argument("--json", action="store_true", help="print the results as JSON")
    args = parser.parse_args(argv)
    env = os.environ if environ is None else environ
    base_url = args.base_url or env.get("DTC_BASE_URL")
    folders = args.case_study or [f for f in ("data/gpca", "data/gpca-xl") if (ROOT / f).is_dir()]
    try:
        results = [
            measure(folder, args.context, args.chars_per_token, base_url, args.model, fetch) for folder in folders
        ]
    except (OSError, KeyError, ValueError, run.HarnessError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(results, indent=1))
    else:
        print("\n".join(report(result, args.chars_per_token) for result in results))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
