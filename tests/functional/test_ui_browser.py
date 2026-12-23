"""Browser test of the web chat (plan step X12, FR-UI-01): a real page asks the demo question and shows the answer.

`tests/functional/test_ui_web_chat.py` drives the server protocol of the page without rendering it. This test opens
the page itself in a headless Chromium driven by Playwright: it types the demo question in the chat input, presses the
send button, and reads what the page renders: the step of the tool call, the answer with the identifiers of the
artifacts as links to their section of the artifacts page, and the picture of the subgraph. A second test drafts a test
case and presses Cancel, then Confirm: only the second one writes to the working copy. The server is the same
`dtc serve` process in replay mode (no credential).

The browser itself is not a Python package: it is installed with `python -m playwright install chromium` (CI:
`--with-deps`). Where it is missing, or where the driver of Playwright cannot start (as in the Docker image, which has
no browser), the test is skipped, except in CI (variable `CI` set, as on GitHub Actions), where it fails so that the
check can never pass silently.
"""

import os

import pytest
from test_ui_web_chat import DRAFTED_FOR, EXPECTED, NEW_TEST_CASE, QUESTION, files_of, served_chat

from digital_thread_copilot.ui import render

sync_api = pytest.importorskip("playwright.sync_api")

pytestmark = pytest.mark.functional

ANSWER_TIMEOUT_MS = 60_000
MISSING_BROWSER = "Executable doesn't exist"


def skip_outside_ci(reason):
    """Skips the test where the browser cannot run, except in CI, where the caller raises the error instead."""
    if os.environ.get("CI"):
        return
    pytest.skip(reason)


@pytest.fixture(scope="module")
def browser():
    # The driver of Playwright is a Node program shipped in the wheel. It does not start on a system that lacks one of
    # its libraries, such as libatomic on the python:3.12-slim image of the Dockerfile: the error is then a plain
    # Exception, raised before any browser is launched.
    try:
        playwright = sync_api.sync_playwright().start()
    except Exception as error:
        skip_outside_ci(f"the driver of Playwright does not start here: {error}")
        raise
    try:
        try:
            chromium = playwright.chromium.launch()
        except sync_api.Error as error:
            if MISSING_BROWSER in str(error):
                skip_outside_ci("Chromium of Playwright is not installed: python -m playwright install chromium")
            raise
        try:
            yield chromium
        finally:
            chromium.close()
    finally:
        playwright.stop()


@pytest.fixture(scope="module")
def chat_page(browser, tmp_path_factory):
    with served_chat(tmp_path_factory.mktemp("browser-chat")) as url:
        page = browser.new_page()
        try:
            page.goto(url + "/")
            yield page
        finally:
            page.close()


@pytest.mark.req("FR-UI-01", "FR-UI-02")
def test_browser_asks_the_demo_question_and_renders_the_answer(chat_page):
    expect = sync_api.expect
    page = chat_page

    chat_input = page.locator("#chat-input")
    expect(chat_input).to_be_visible(timeout=ANSWER_TIMEOUT_MS)
    chat_input.fill(QUESTION)
    send = page.locator("#chat-submit")
    expect(send).to_be_enabled()
    send.click()

    answer = page.locator('[data-step-type="assistant_message"]').filter(has_text="Cited artifacts")
    expect(answer).to_have_count(1, timeout=ANSWER_TIMEOUT_MS)
    expect(page.locator('[data-step-type="user_message"]')).to_contain_text(QUESTION)
    for identifier in EXPECTED:
        expect(answer).to_contain_text(identifier)
        link = answer.locator(f'a[href="{render.artifact_url(identifier)}"]').first
        expect(link).to_be_visible()
        expect(link).to_have_text(identifier)
    expect(answer).to_contain_text("Trace")

    tool_step = page.locator('[data-step-type="tool"]')
    expect(tool_step.first).to_contain_text("trace GPCA-ME09: ")

    picture = answer.locator("img.inline-image")
    expect(picture).to_have_count(1)
    expect(picture).to_be_visible()
    assert picture.evaluate("image => image.complete && image.naturalWidth > 0"), "the picture of the subgraph loads"


def send(page, text):
    page.locator("#chat-input").fill(text)
    button = page.locator("#chat-submit")
    sync_api.expect(button).to_be_enabled(timeout=ANSWER_TIMEOUT_MS)
    button.click()


@pytest.mark.req("FR-GRD-02")
def test_browser_writes_a_draft_only_after_the_button_confirm(browser, tmp_path):
    expect = sync_api.expect
    with served_chat(tmp_path) as url:
        copy = tmp_path / "gpca"
        page = browser.new_page()
        try:
            page.goto(url + "/")
            expect(page.locator("#chat-input")).to_be_visible(timeout=ANSWER_TIMEOUT_MS)
            before = files_of(copy)

            send(page, f"/draft {DRAFTED_FOR}")
            cancel = page.get_by_role("button", name="Cancel", exact=True)
            expect(cancel).to_be_visible(timeout=ANSWER_TIMEOUT_MS)
            assert files_of(copy) == before, "showing the proposal writes nothing"
            cancel.click()
            expect(page.get_by_text(f"Cancelled: {NEW_TEST_CASE} was not written")).to_be_visible(
                timeout=ANSWER_TIMEOUT_MS
            )
            assert files_of(copy) == before, "a cancelled proposal writes nothing"

            send(page, f"/draft {DRAFTED_FOR}")
            confirm = page.get_by_role("button", name="Confirm", exact=True)
            expect(confirm).to_be_visible(timeout=ANSWER_TIMEOUT_MS)
            confirm.click()
            expect(page.get_by_text(f"Confirmed: {NEW_TEST_CASE} written")).to_be_visible(timeout=ANSWER_TIMEOUT_MS)
            changed = {name for name, content in files_of(copy).items() if before.get(name) != content}
            assert changed == {str((copy / "tests" / "test-cases.yaml").relative_to(copy))}
        finally:
            page.close()
