"""Demonstration without credential (plan step H7, NFR-OPS-03; ADR-0010, decision T11).

`dtc demo` runs as a separate process, from another folder, with every credential and every `DTC_*` setting
removed from the environment: the model is then the replay of the recorded answers. The scenario is run once
per set of recordings: `tests/fixtures/replay/` (the development model) and each subfolder holding the answers
of another model (K4). The image of the single command of F4 runs these tests while it is built.
"""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

pytestmark = pytest.mark.functional

ROOT = Path(__file__).resolve().parents[2]
REPLAY = ROOT / "tests" / "fixtures" / "replay"
RECORDINGS = [REPLAY, *sorted(folder for folder in REPLAY.iterdir() if folder.is_dir() and any(folder.glob("*.json")))]
SECRETS = ("TOKEN", "KEY", "SECRET", "PASSWORD")


def without_credentials() -> dict[str, str]:
    return {
        name: value
        for name, value in os.environ.items()
        if not name.startswith(("DTC_", "COPILOT_")) and not any(word in name.upper() for word in SECRETS)
    }


def models_of(folder: Path) -> list[str]:
    return sorted({json.loads(path.read_text(encoding="utf-8"))["model"] for path in folder.glob("*.json")})


@pytest.mark.req("NFR-OPS-03")
@pytest.mark.parametrize("folder", RECORDINGS, ids=[folder.name for folder in RECORDINGS])
def test_the_demonstration_scenario_passes_without_any_credential(folder, tmp_path):
    environment = without_credentials()
    if folder != REPLAY:
        environment["DTC_REPLAY_DIR"] = str(folder)
    result = subprocess.run(
        [sys.executable, "-m", "digital_thread_copilot", "demo"],
        capture_output=True,
        text=True,
        check=False,
        cwd=tmp_path,
        env=environment,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert f"model: replay of recorded answers ({', '.join(models_of(folder))})" in result.stdout
    assert result.stdout.rstrip().endswith("5/5 steps passed")
