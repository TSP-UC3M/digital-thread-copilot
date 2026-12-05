"""Tests of scripts/export_github.py (plan step J1): rendering only, no call to GitHub."""

import importlib.util
import pathlib

SCRIPT = pathlib.Path(__file__).resolve().parents[2] / "scripts" / "export_github.py"
spec = importlib.util.spec_from_file_location("export_github", SCRIPT)
export_github = importlib.util.module_from_spec(spec)
spec.loader.exec_module(export_github)


def raw_issue(number, state, labels, milestone=None, closed=None, title="[J1] Site"):
    return {
        "number": number,
        "title": title,
        "state": state,
        "labels": [{"name": name} for name in labels],
        "milestone": {"title": milestone} if milestone else None,
        "assignees": [{"login": "Selen-e"}, {"login": "Froostiez"}],
        "createdAt": "2026-11-16T10:00:00Z",
        "closedAt": closed,
        "url": f"https://github.com/TSP-UC3M/digital-thread-copilot/issues/{number}",
    }


def export(issues):
    return {
        "repository": "TSP-UC3M/digital-thread-copilot",
        "exported_at": "2026-12-09T18:00:00Z",
        "milestones": [
            export_github.normalize_milestone(
                {"title": "OE1", "due_on": "2026-11-22T23:59:59Z", "state": "CLOSED", "description": "State | art"}
            )
        ],
        "issues": [export_github.normalize_issue(issue) for issue in issues],
    }


def test_sprint_of_reads_the_sprint_label():
    assert export_github.sprint_of(["priority:must", "sprint:3"]) == "3"
    assert export_github.sprint_of(["type:docs"]) == "none"


def test_normalize_issue_keeps_a_stable_form():
    raw = raw_issue(65, "CLOSED", ["sprint:1", "area:docs-vv"], "OE1", "2026-11-22T20:00:00Z")
    issue = export_github.normalize_issue(raw)
    assert issue["state"] == "closed"
    assert issue["labels"] == ["area:docs-vv", "sprint:1"]
    assert issue["assignees"] == ["Froostiez", "Selen-e"]
    assert (issue["created"], issue["closed"], issue["milestone"]) == ("2026-11-16", "2026-11-22", "OE1")


def test_render_counts_per_sprint_and_milestone():
    page = export_github.render(
        export(
            [
                raw_issue(1, "CLOSED", ["sprint:1"], "OE1", "2026-11-20T10:00:00Z"),
                raw_issue(2, "OPEN", ["sprint:1"], "OE1"),
                raw_issue(3, "OPEN", ["type:bug"]),
            ]
        )
    )
    assert "exported on 2026-12-09 18:00 UTC" in page
    assert "| 1 | 2 | 1 | 1 |" in page
    assert "| none | 1 | 0 | 1 |" in page
    assert "| Total | 3 | 1 | 2 |" in page
    assert "| OE1 | 2026-11-22 | closed | 2 | 1 | 1 | State \\| art |" in page


def test_render_escapes_titles_and_links_issues():
    page = export_github.render(export([raw_issue(7, "OPEN", ["sprint:4"], title="[K3] Slides | video")]))
    assert "| [#7](https://github.com/TSP-UC3M/digital-thread-copilot/issues/7) | [K3] Slides \\| video |" in page
