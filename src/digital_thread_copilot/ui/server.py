"""Start the web chat: the Chainlit server with the handlers of `ui.chat` (plan step H8, ADR-0007).

Chainlit keeps its runtime files (configuration, translations, uploaded files) in an application folder that it
creates when it is imported; `serve` points it to a folder outside the repository before the import. The server
starts headless: it never opens a browser. Uploading files is turned off: the copilot reads the graph only, so a file
attached to a message would be stored by Chainlit and then ignored.
"""

import os
from collections.abc import Sequence
from pathlib import Path

from digital_thread_copilot.ui.assets import PUBLIC_FILES
from digital_thread_copilot.ui.render import ARTIFACTS_PAGE, DRAFT_COMMAND, REVIEW_COMMAND, Ask, Workspace

NAME = "Digital thread copilot"

README = """# Digital thread copilot

Ask a question on the digital thread of the GPCA infusion pump: requirements, SysML v2 model elements, \
test cases and their last results. Each answer lists the tools the copilot called, writes the links they \
returned as a trace (model element, requirement, test case, result) and cites the identifiers of the \
artifacts it rests on (for example `GPCA-R03`, `GPCA-ME09`, `GPCA-T06`). Each identifier links to its \
section of the [case study artifacts]({page}).

In replay mode (the default, no credential needed), only the recorded questions have an answer: use the \
suggested questions.

To draft a test case for a requirement without one, type `{draft} GPCA-R12` (also suggested). The draft is \
shown with the buttons Confirm and Cancel: nothing is written until you confirm, and only to a working copy of \
the case study, never to the files of the repository.

To review a change, type `{review} GPCA-ME03 GPCA-R01` with the identifiers of the changed artifacts, or \
`{review}` alone for the artifacts written to the working copy: the report lists the artifacts each change \
affects, the test cases to re-run and the requirements left without a test. A review writes nothing.
"""


def prepare(app_root: Path) -> None:
    """Write the welcome text, the logo, the favicon and the theme in the Chainlit application folder."""
    public = app_root / "public"
    public.mkdir(parents=True, exist_ok=True)
    welcome = README.format(page=ARTIFACTS_PAGE, draft=DRAFT_COMMAND, review=REVIEW_COMMAND)
    (app_root / "chainlit.md").write_text(welcome, encoding="utf-8")
    for name, content in PUBLIC_FILES.items():
        (public / name).write_text(content, encoding="utf-8")


def serve(
    ask: Ask, starters: Sequence[str], host: str, port: int, app_root: Path, workspace: Workspace | None = None
) -> None:
    """Run the web chat until the process is stopped; `workspace` drafts and writes the confirmed proposals."""
    prepare(app_root)
    os.environ["CHAINLIT_APP_ROOT"] = str(app_root)
    os.environ["CHAINLIT_HOST"] = host
    os.environ["CHAINLIT_PORT"] = str(port)

    from chainlit.cli import run_chainlit
    from chainlit.config import config

    from digital_thread_copilot.ui import chat

    chat.configure(ask, starters, workspace)
    config.run.headless = True
    config.ui.name = NAME
    config.features.spontaneous_file_upload.enabled = False
    run_chainlit(str(Path(__file__).with_name("app.py")))
