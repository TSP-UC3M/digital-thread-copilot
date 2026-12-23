"""Configuration check of the clean-room path (plan steps F4 and F5, NFR-OPS-01).

These tests read the files of the evaluator's path; they do not run it. The evidence that the path
works is the job `clean-room` of `.github/workflows/clean-room.yml`, green on the pull request and on
`main`, which runs the single command from an archive of the repository on a clean runner.
"""

import pathlib
import re

import pytest
import yaml

from digital_thread_copilot import llm
from digital_thread_copilot.__main__ import build_parser

ROOT = pathlib.Path(__file__).resolve().parents[2]
COMMAND = "docker compose up --build --wait"


def load_yaml(name: str) -> dict:
    return yaml.safe_load((ROOT / name).read_text(encoding="utf-8"))


@pytest.mark.req("NFR-OPS-01")
def test_clean_room_configuration():
    dockerfile = (ROOT / "Dockerfile").read_text(encoding="utf-8")
    for step in ("python scripts/dev.py install", "python scripts/dev.py check", "python -m mkdocs build --strict"):
        assert step in dockerfile, f"the image build must run: {step}"
    assert "EXPOSE 8000" in dockerfile
    assert 'CMD ["dtc", "serve", "--host", "0.0.0.0", "--port", "8000"]' in dockerfile, "the image serves the web chat"

    service = load_yaml("compose.yaml")["services"]["copilot"]
    assert service["build"] == "."
    assert "127.0.0.1:8000:8000" in service["ports"]
    assert all(port.startswith("127.0.0.1:") for port in service["ports"]), "the chat has no login: local address only"
    assert "http://localhost:8000/" in " ".join(service["healthcheck"]["test"])

    workflow_text = (ROOT / ".github" / "workflows" / "clean-room.yml").read_text(encoding="utf-8")
    workflow = yaml.safe_load(workflow_text)
    assert "git archive" in workflow_text
    assert COMMAND in workflow_text
    assert COMMAND in (ROOT / "docs" / "operations.md").read_text(encoding="utf-8")
    triggers = workflow.get("on", workflow.get(True))  # PyYAML reads the key `on` as True
    assert triggers["push"]["tags"] == ["v*"]


@pytest.mark.req("NFR-OPS-01")
def test_clean_room_release_configuration():
    workflow = load_yaml(".github/workflows/clean-room.yml")
    assert workflow["permissions"] == {"contents": "read"}
    release = workflow["jobs"]["release"]
    assert release["needs"] == "clean-room"
    assert release["permissions"] == {"contents": "write"}
    assert release["if"] == "startsWith(github.ref, 'refs/tags/v')"
    assert "permissions" not in workflow["jobs"]["clean-room"]


def test_the_settings_of_a_live_model_reach_the_container_without_a_value_in_the_file():
    service = load_yaml("compose.yaml")["services"]["copilot"]
    settings = set(re.findall(r"^\| `(DTC_\w+)` \|", llm.__doc__, re.M)) - {"DTC_REPLAY_DIR"}  # a folder of the image
    assert set(service["environment"]) == settings, "names only: a value, above all a key, is never written here"
    assert "host.docker.internal:host-gateway" in service["extra_hosts"]


def test_build_context_leaves_out_local_files_and_secrets():
    ignored = (ROOT / ".dockerignore").read_text(encoding="utf-8").split()
    for entry in (".git", ".venv", ".env", "site", "reports"):
        assert entry in ignored


def test_the_chat_answers_only_on_this_computer_by_default():
    assert build_parser().parse_args(["serve"]).host == "127.0.0.1", "the chat has no login"
