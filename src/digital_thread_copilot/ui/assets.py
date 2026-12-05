"""Look of the web chat: logo, favicon, theme and colours of the artifact kinds (plan steps H8, H9).

Written as text here, not shipped as package data, so that the installed package needs no data file:
`ui.server.prepare` writes them in the `public` folder of the Chainlit application folder, where Chainlit serves
them (`logo_light.*`, `logo_dark.*`, `favicon.*`, `theme.json`). The indigo of the theme is the one of the
documentation site (`mkdocs.yml`, palette `indigo`).
"""

import json

KIND_COLOURS = {
    "model_element": "#3949ab",
    "requirement": "#00897b",
    "test_case": "#ef6c00",
    "test_result": "#6d4c41",
    "artifact": "#757575",
}
"""One colour per kind of artifact, in the trace chain order; used by the logo and by the subgraph view."""

KIND_LABELS = {
    "model_element": "Model element",
    "requirement": "Requirement",
    "test_case": "Test case",
    "test_result": "Test result",
    "artifact": "Artifact",
}

STATUS_COLOURS = {"passed": "#2e7d32", "failed": "#c62828", "not-run": "#757575", "no-result": "#757575"}
"""Colour of the last recorded status of a test, in the subgraph view."""


def _logo(text_colour: str) -> str:
    nodes = "".join(
        f'<circle cx="{12 + 22 * index}" cy="20" r="7" fill="{KIND_COLOURS[kind]}"/>'
        for index, kind in enumerate(("model_element", "requirement", "test_case", "test_result"))
    )
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="300" height="40" viewBox="0 0 300 40" '
        'role="img" aria-label="Digital thread copilot">'
        '<line x1="12" y1="20" x2="78" y2="20" stroke="#9e9e9e" stroke-width="3"/>'
        f"{nodes}"
        f'<text x="96" y="26" font-family="Inter, Segoe UI, Helvetica, Arial, sans-serif" font-size="18" '
        f'font-weight="600" fill="{text_colour}">Digital thread copilot</text>'
        "</svg>\n"
    )


LOGO_LIGHT = _logo("#1a237e")
LOGO_DARK = _logo("#e8eaf6")

FAVICON = (
    '<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32">'
    '<rect width="32" height="32" rx="6" fill="#3949ab"/>'
    '<line x1="8" y1="16" x2="24" y2="16" stroke="#ffffff" stroke-width="2"/>'
    '<circle cx="8" cy="16" r="4" fill="#ffffff"/><circle cx="16" cy="16" r="4" fill="#80cbc4"/>'
    '<circle cx="24" cy="16" r="4" fill="#ffcc80"/>'
    "</svg>\n"
)

THEME = {
    "variables": {
        "light": {"--primary": "231 48% 45%", "--primary-foreground": "0 0% 100%", "--ring": "231 48% 45%"},
        "dark": {"--primary": "231 60% 70%", "--primary-foreground": "231 50% 12%", "--ring": "231 60% 70%"},
    }
}
"""Variables of the Chainlit theme (`public/theme.json`): only the primary colour changes, to the indigo of the site."""

PUBLIC_FILES = {
    "logo_light.svg": LOGO_LIGHT,
    "logo_dark.svg": LOGO_DARK,
    "favicon.svg": FAVICON,
    "theme.json": json.dumps(THEME, indent=2) + "\n",
}
"""Files written in the `public` folder of the Chainlit application folder."""
