"""Model providers of the copilot (Strategy, ADR-0010): a live model or the replay of recorded turns.

The provider is chosen by environment settings only:

| Setting | Meaning | Default |
| --- | --- | --- |
| `DTC_LLM_MODE` | `live` or `replay` | `replay` |
| `DTC_MODEL` | model name, required in live mode | |
| `DTC_PROVIDER_TYPE` | `openai`, `azure`, `anthropic` or `google` (used with `DTC_BASE_URL`) | `openai` |
| `DTC_BASE_URL` | endpoint of the provider (bring your own key), e.g. `http://localhost:11434/v1` | |
| `DTC_API_KEY` | key of the provider, if it needs one | |
| `DTC_WIRE_API` | `completions` or `responses` | `completions` |
| `DTC_REASONING_EFFORT` | reasoning setting passed to the SDK, for example `none` | |
| `DTC_TIMEOUT` | seconds to wait for one answer | `600` |
| `DTC_REPLAY_DIR` | folder of the recorded turns in replay mode | `tests/fixtures/replay` of the repository |

Without `DTC_BASE_URL`, the live model uses the GitHub Copilot login of the machine.

The setting `DTC_CONFIGURATION` (`copilot` or `llm-only`, default `copilot`) is read by
`copilot.agent.configuration_from_environment`, not here: it changes the tools and the system message given
to the model, never the model or its parameters (plan step H6).
"""

import os
from collections.abc import Mapping
from pathlib import Path

from digital_thread_copilot.copilot.ports import Model

DEFAULT_REPLAY_DIR = Path(__file__).resolve().parents[3] / "tests" / "fixtures" / "replay"
"""Recorded answers of the repository, found from the package and not from the current folder (plan step H7)."""


class ConfigurationError(ValueError):
    """An environment setting is missing or invalid."""


def model_from_environment(environ: Mapping[str, str] | None = None) -> Model:
    """Return the live or replay model described by the environment."""
    env = os.environ if environ is None else environ
    mode = env.get("DTC_LLM_MODE", "replay")
    if mode == "replay":
        from digital_thread_copilot.llm.replay import ReplayModel

        return ReplayModel(Path(env.get("DTC_REPLAY_DIR", str(DEFAULT_REPLAY_DIR))))
    if mode == "live":
        from digital_thread_copilot.llm.live import LiveModel

        return LiveModel.from_environment(env)
    raise ConfigurationError(f"DTC_LLM_MODE must be live or replay, not {mode!r}")
