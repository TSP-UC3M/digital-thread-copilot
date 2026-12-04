"""Start the web chat: the Chainlit server with the handlers of `ui.chat` (plan step H8, ADR-0007).

Chainlit keeps its runtime files (configuration, translations, uploaded files) in an application folder that it
creates when it is imported; `serve` points it to a folder outside the repository before the import. The server
starts headless: it never opens a browser. Uploading files is turned off: the copilot reads the graph only, so a file
attached to a message would be stored by Chainlit and then ignored.
"""

import os
from collections.abc import Sequence
from pathlib import Path

from digital_thread_copilot.ui.render import Ask

NAME = "Digital thread copilot"

README = """# Digital thread copilot

Ask a question on the digital thread of the GPCA infusion pump: requirements, SysML v2 model elements,
test cases and their last results. Each answer lists the tools the copilot called and cites the
identifiers of the artifacts it rests on (for example `GPCA-R03`, `GPCA-ME09`, `GPCA-T06`).

In replay mode (the default, no credential needed), only the recorded questions have an answer: use the
suggested questions.
"""


def serve(ask: Ask, starters: Sequence[str], host: str, port: int, app_root: Path) -> None:
    """Run the web chat until the process is stopped."""
    app_root.mkdir(parents=True, exist_ok=True)
    readme = app_root / "chainlit.md"
    readme.write_text(README, encoding="utf-8")
    os.environ["CHAINLIT_APP_ROOT"] = str(app_root)
    os.environ["CHAINLIT_HOST"] = host
    os.environ["CHAINLIT_PORT"] = str(port)

    from chainlit.cli import run_chainlit
    from chainlit.config import config

    from digital_thread_copilot.ui import chat

    chat.configure(ask, starters)
    config.run.headless = True
    config.ui.name = NAME
    config.features.spontaneous_file_upload.enabled = False
    run_chainlit(str(Path(__file__).with_name("app.py")))
