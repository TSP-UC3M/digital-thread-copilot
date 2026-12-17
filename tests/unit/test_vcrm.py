"""Unit tests of scripts/vcrm.py on hand-made baselines and evidence (plan step F7)."""

import csv
import importlib.util
import json
import pathlib
import re
import sys

import pytest
import yaml

ROOT = pathlib.Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "vcrm.py"
spec = importlib.util.spec_from_file_location("vcrm", SCRIPT)
vcrm = importlib.util.module_from_spec(spec)
sys.modules["vcrm"] = vcrm  # dataclasses look the module up by name
spec.loader.exec_module(vcrm)


def requirement(rid, method="test", priority="M", **verification):
    return {
        "id": rid,
        "module": "Tools",
        "text": f"The system shall do {rid}.",
        "verification": {"method": method, "criterion": f"criterion of {rid}", **verification},
        "traces_to": ["OE4"],
        "priority": priority,
        "status": "unchanged",
    }


@pytest.fixture
def run(tmp_path, monkeypatch):
    """Write the baseline and the evidence, run the script, return (exit code, matrix text, output folder)."""
    for name in ("GITHUB_RUN_ID", "GITHUB_REPOSITORY", "GITHUB_SERVER_URL", "RUNNER_OS"):
        monkeypatch.delenv(name, raising=False)

    def _run(requirements=None, evidence=None, *options, exceptions=None):
        # The accepted exceptions of the repository never leak into a hand-made baseline.
        args = ["--out", str(tmp_path / "reports"), "--evidence", str(tmp_path / "evidence.json")]
        args += ["--exceptions", str(tmp_path / "exceptions.yaml")]
        if exceptions is not None:
            (tmp_path / "exceptions.yaml").write_text(yaml.safe_dump({"exceptions": exceptions}), encoding="utf-8")
        baseline = tmp_path / "requirements.yaml"
        if requirements is not None:
            baseline.write_text(yaml.safe_dump(requirements), encoding="utf-8")
        args += ["--requirements", str(baseline)]
        if evidence is not None:
            (tmp_path / "evidence.json").write_text(json.dumps(evidence), encoding="utf-8")
        code = vcrm.main([*args, *options])
        return code, (tmp_path / "reports" / "vcrm.md").read_text(encoding="utf-8"), tmp_path / "reports"

    return _run


def statuses(text):
    """Status column of the compact table, by identifier."""
    rows = [line.split("|") for line in text.splitlines() if line.startswith("| R-")]
    return {cells[1].strip(): cells[5].strip().strip("*") for cells in rows if len(cells) == 8}


def test_status_of_test_method_requirements_follows_their_tests(run):
    baseline = {"requirements": [requirement(r) for r in ("R-1", "R-2", "R-3", "R-4")]}
    evidence = {
        "t::a": {"requirements": ["R-1"], "outcome": "passed"},
        "t::b": {"requirements": ["R-1", "R-2"], "outcome": "passed"},
        "t::c": {"requirements": ["R-2"], "outcome": "failed"},
        "t::d": {"requirements": ["R-3"], "outcome": "skipped"},
    }
    code, text, _ = run(baseline, evidence)
    assert statuses(text) == {"R-1": "Passed", "R-2": "Failed", "R-3": "In progress", "R-4": "No evidence"}
    assert "| 4 | 1 | 1 | 0 | 1 | 1 | 25 % |" in text
    assert "- `t::c` (R-2)" in text
    assert code == 1  # R-2 is Failed


def test_removed_requirement_is_not_listed_and_a_test_citing_it_is_an_error(run):
    removed = requirement("R-9") | {"status": "removed"}
    baseline = {"requirements": [requirement("R-1"), removed]}
    evidence = {
        "t::a": {"requirements": ["R-1"], "outcome": "passed"},
        "t::z": {"requirements": ["R-9"], "outcome": "passed"},
    }
    code, text, _ = run(baseline, evidence)
    assert set(statuses(text)) == {"R-1"}
    assert "Removed requirements, not listed: 1." in text
    assert "- `t::z` cites R-9" in text
    assert code == 1


def test_unknown_identifier_fails_the_consistency_rule(run):
    code, text, _ = run(
        {"requirements": [requirement("R-1")]}, {"t::a": {"requirements": ["R-404"], "outcome": "passed"}}
    )
    assert code == 1
    assert "- `t::a` cites R-404" in text


def test_manual_method_needs_evidence_to_be_passed(run):
    without = requirement("R-1", method="inspection", status="passed")
    with_evidence = requirement("R-2", method="analysis", status="passed", evidence="PR 42 review")
    pending = requirement("R-3", method="demonstration")
    code, text, _ = run({"requirements": [without, with_evidence, pending]}, {})
    assert statuses(text) == {"R-1": "Passed", "R-2": "Passed", "R-3": "Pending"}
    assert code == 1  # R-1 has no evidence


def test_exit_rules_coverage_and_complete_only_concern_must_requirements(run):
    baseline = {
        "requirements": [
            requirement("R-1"),
            requirement("R-2", priority="S"),
            requirement("R-3", method="inspection"),
        ]
    }
    evidence = {"t::a": {"requirements": ["R-1"], "outcome": "skipped"}}
    assert run(baseline, evidence)[0] == 0
    assert run(baseline, evidence, "--fail-on", "coverage")[0] == 0  # R-1 has a test; R-2 is a should
    assert run(baseline, {}, "--fail-on", "coverage")[0] == 1
    assert run(baseline, evidence, "--fail-on", "complete")[0] == 1  # R-1 in progress, R-3 pending


def test_without_baseline_the_matrix_only_counts_the_evidence(run):
    evidence = {
        "t::a": {"requirements": ["R-1"], "outcome": "passed"},
        "t::b": {"requirements": [], "outcome": "passed"},
    }
    code, text, _ = run(None, evidence)
    assert code == 0
    assert "No requirements baseline in the repository yet" in text
    assert "Tests run: 2, of which 1 carry a requirement identifier." in text


def test_validation_activities_are_listed_apart_and_identifiers_are_unique(run):
    baseline = {
        "requirements": [requirement("R-1")],
        "validation_activities": [
            {"id": "VAL-01", "need": "Answers help the engineer", "method": "analysis", "criterion": "c"},
            {"id": "R-1", "need": "duplicate", "method": "demonstration", "criterion": "c"},
        ],
    }
    code, text, _ = run(baseline, {"t::a": {"requirements": ["R-1"], "outcome": "passed"}})
    section = text.split("### Validation activities")[1].split("<details>")[0]
    assert "| VAL-01 | Answers help the engineer | Analysis (A) | c | Pending |  |" in section
    assert code == 1  # R-1 used twice


def test_csv_has_the_twelve_columns_of_the_course_template(run):
    baseline = {"requirements": [requirement("R-1", method="analysis", criterion="a | b")]}
    _, text, folder = run(baseline, {})
    with (folder / "vcrm.csv").open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    assert tuple(rows[0]) == vcrm.COLUMNS
    assert rows[0]["Acceptance criterion"] == "a | b"
    assert "a \\| b" in text  # escaped in Markdown, kept as is in the CSV


def test_summary_file_receives_the_matrix(run, tmp_path):
    summary = tmp_path / "summary.md"
    summary.write_text("before\n", encoding="utf-8")
    run({"requirements": [requirement("R-1")]}, {}, "--summary", str(summary))
    assert summary.read_text(encoding="utf-8").startswith("before\n## Verification matrix (VCRM)")


def test_ci_run_gives_a_link_to_the_github_run(monkeypatch):
    monkeypatch.setenv("GITHUB_RUN_ID", "123")
    monkeypatch.setenv("GITHUB_REPOSITORY", "org/repo")
    monkeypatch.setenv("GITHUB_SERVER_URL", "https://github.com")
    monkeypatch.setenv("RUNNER_OS", "Linux")
    environment, link = vcrm.ci_run()
    assert environment.startswith("GitHub Actions, Linux, Python ")
    assert link == "[CI run 123](https://github.com/org/repo/actions/runs/123)"


def test_failed_validation_activity_is_reported_without_failing_the_job(run):
    rejected = {
        "id": "VAL-01",
        "need": "n",
        "method": "analysis",
        "criterion": "c",
        "status": "failed",
        "evidence": "I4",
    }
    code, text, _ = run(
        {"requirements": [requirement("R-1", method="inspection")], "validation_activities": [rejected]}, {}
    )
    assert "| VAL-01 | n | Analysis (A) | c | Failed | I4 |" in text
    assert code == 0


def test_gate_of_f7_fails_when_a_must_requirement_has_no_test(run, capsys):
    # Gate of step F7 run in CI: a skipped placeholder counts as a test (decision PAR-2), a missing test does not.
    baseline = {"requirements": [requirement("R-1"), requirement("R-2")]}
    placeholder = {"t::p": {"requirements": ["R-1"], "outcome": "skipped"}}
    both = placeholder | {"t::q": {"requirements": ["R-2"], "outcome": "skipped"}}
    assert run(baseline, both, "--fail-on", "coverage")[0] == 0
    code, text, _ = run(baseline, placeholder, "--fail-on", "coverage")
    assert code == 1
    assert "R-2: must requirement verified by test has no test" in capsys.readouterr().err
    assert statuses(text)["R-1"] == "In progress"


def section(text, title):
    """Lines of one section of a generated page, from its title to the next title of the same level."""
    return text.split(title + "\n", 1)[1].split("\n## ", 1)[0].splitlines()


def table_ids(lines):
    return [line.split("|")[1].strip() for line in lines if line.startswith("| R-")]


def test_report_lists_every_must_with_its_evidence_and_each_gap_with_its_reason(run, tmp_path):
    # Report of step J3: a must is verified when Passed; the reason of a gap comes from the baseline.
    baseline = {
        "requirements": [
            requirement("R-1"),
            requirement("R-2", observations="placeholder only, decision X"),
            requirement("R-3", method="inspection", status="passed", evidence="PR 42"),
            requirement("R-4", method="inspection"),
            requirement("R-5", priority="S"),
        ]
    }
    evidence = {
        "tests/unit/test_a.py::test_one": {"requirements": ["R-1"], "outcome": "passed"},
        "tests/unit/test_a.py::test_two[x]": {"requirements": ["R-1"], "outcome": "passed"},
        "tests/unit/planned/test_p.py::test_r2": {"requirements": ["R-2"], "outcome": "skipped"},
    }
    report = tmp_path / "verification-report.md"
    code, _, _ = run(baseline, evidence, "--fail-on", "coverage", "--report", str(report))
    text = report.read_text(encoding="utf-8")
    musts = section(text, "## Must requirements")
    assert table_ids(musts) == ["R-1", "R-2", "R-3", "R-4"]
    link = "[test_a.py](https://github.com/TSP-UC3M/digital-thread-copilot/blob/main/tests/unit/test_a.py) (2)"
    assert link in next(line for line in musts if line.startswith("| R-1 |"))
    assert "| Inspection (I) | Passed | PR 42 |" in next(line for line in musts if line.startswith("| R-3 |"))
    assert "| 4 | 2 | 2 | 50 % |" in text
    gaps = section(text, "## Must requirements not verified")
    assert table_ids(gaps) == ["R-2", "R-4"]
    assert "| R-2 | Test (T) | In progress | placeholder only, decision X |" in gaps
    assert f"| R-4 | Inspection (I) | Pending | {vcrm.NO_REASON} |" in gaps
    assert table_ids(section(text, "## Other requirements")) == ["R-5"]
    assert "[Rehearsal on a clean machine](process/rehearsal-clean-machine.md)" in text
    assert code == 0  # the report never changes the exit rule (decision J3-GATE)


def test_report_in_ci_links_the_tests_at_the_commit_of_the_run(run, tmp_path, monkeypatch):
    monkeypatch.setenv("GITHUB_RUN_ID", "123")
    monkeypatch.setenv("GITHUB_REPOSITORY", "org/repo")
    monkeypatch.setenv("GITHUB_SHA", "abcdef1234567")
    report = tmp_path / "verification-report.md"
    evidence = {"tests/unit/test_a.py::test_one": {"requirements": ["R-1"], "outcome": "passed"}}
    run({"requirements": [requirement("R-1")]}, evidence, "--report", str(report))
    text = report.read_text(encoding="utf-8")
    assert "Test results: [CI run 123](https://github.com/org/repo/actions/runs/123), commit `abcdef1`, " in text
    assert "/blob/abcdef1234567/tests/unit/test_a.py) (1)<br>[CI run 123]" in text


def test_report_without_results_invents_no_test_result(run, tmp_path):
    report = tmp_path / "verification-report.md"
    evidence = {"tests/unit/test_a.py::test_one": {"requirements": ["R-1"], "outcome": "passed"}}
    baseline = {"requirements": [requirement("R-1"), requirement("R-2", method="analysis", observations="why")]}
    run(baseline, evidence, "--report", str(report), "--without-results")
    text = report.read_text(encoding="utf-8")
    assert f"Test results: {vcrm.NO_RUN_LABEL}." in text
    assert "| R-1 | The system shall do R-1. | Test (T) | Not run here | Not run here |" in text
    assert table_ids(section(text, "## Must requirements not verified")) == ["R-2"]
    assert "Passed" not in text


def test_committed_report_is_the_generated_report_without_results():
    baseline = yaml.safe_load((ROOT / "requirements" / "requirements.yaml").read_text(encoding="utf-8"))
    exceptions = vcrm.load_exceptions(ROOT / vcrm.EXCEPTIONS_FILE)
    expected = vcrm.to_report(vcrm.build(baseline, {}, exceptions), vcrm.NO_RUN_LABEL, None)
    page = (ROOT / "docs" / "verification-report.md").read_text(encoding="utf-8")
    assert page == expected, "run: python scripts/vcrm.py --report docs/verification-report.md --without-results"


def test_each_must_that_cannot_be_verified_yet_has_a_reason_in_the_baseline():
    # A must kept as a placeholder (decision PAR-2) or not yet verified by a member is listed with its reason.
    planned = "".join(
        path.read_text(encoding="utf-8") for path in (ROOT / "tests" / "unit" / "planned").glob("test_*.py")
    )
    placeholders = set(re.findall(r'req\("([^"]+)"\)', planned))
    baseline = yaml.safe_load((ROOT / "requirements" / "requirements.yaml").read_text(encoding="utf-8"))
    for req in baseline["requirements"]:
        if req["priority"] != "M" or req["status"] == "removed":
            continue
        ver = req["verification"]
        open_ = req["id"] in placeholders if ver["method"] == "test" else ver.get("status", "pending") != "passed"
        if open_:
            assert ver.get("observations", "").strip(), f"{req['id']}: give the reason in verification.observations"


# Gate `complete` with accepted exceptions (plan step X10).


def exception(rid, reason="reason of the exception"):
    return {"id": rid, "reason": reason}


def test_gate_complete_fails_on_a_must_not_passed_unless_it_is_an_accepted_exception(run, capsys):
    baseline = {"requirements": [requirement("R-1"), requirement("R-2"), requirement("R-3", method="inspection")]}
    evidence = {
        "t::a": {"requirements": ["R-1"], "outcome": "passed"},
        "t::b": {"requirements": ["R-2"], "outcome": "skipped"},
    }
    code, _, _ = run(baseline, evidence, "--fail-on", "complete")
    assert code == 1
    err = capsys.readouterr().err
    assert "R-2: must requirement not Passed (In progress) and not an accepted exception" in err
    assert "R-3: must requirement not Passed (Pending) and not an accepted exception" in err
    assert "R-1" not in err
    accepted = [exception("R-2"), exception("R-3")]
    code, text, _ = run(baseline, evidence, "--fail-on", "complete", exceptions=accepted)
    assert code == 0
    assert "Accepted exceptions (requirements/verification-exceptions.yaml): R-2, R-3." in text


def test_gate_complete_fails_on_an_exception_that_is_no_longer_true(run, capsys):
    baseline = {
        "requirements": [
            requirement("R-1"),
            requirement("R-2", priority="S"),
            requirement("R-9") | {"status": "removed"},
        ]
    }
    evidence = {"t::a": {"requirements": ["R-1"], "outcome": "passed"}}
    accepted = [exception("R-1"), exception("R-2"), exception("R-9"), exception("R-404")]
    code, _, _ = run(baseline, evidence, "--fail-on", "complete", exceptions=accepted)
    assert code == 1
    err = capsys.readouterr().err
    assert "R-1: Passed, remove its accepted exception from requirements/verification-exceptions.yaml" in err
    assert "R-2: accepted exception for a requirement that is not a must" in err
    assert "R-9: accepted exception for an unknown or removed requirement" in err
    assert "R-404: accepted exception for an unknown or removed requirement" in err
    # Other rules do not read the exceptions: the gate of step F7 still passes.
    assert run(baseline, evidence, "--fail-on", "coverage", exceptions=accepted)[0] == 0


def test_an_exception_never_hides_a_failed_requirement_or_a_missing_test(run, capsys):
    baseline = {"requirements": [requirement("R-1"), requirement("R-2")]}
    evidence = {"t::a": {"requirements": ["R-1"], "outcome": "failed"}}
    accepted = [exception("R-1"), exception("R-2")]
    code, _, _ = run(baseline, evidence, "--fail-on", "complete", exceptions=accepted)
    assert code == 1
    err = capsys.readouterr().err
    assert "R-1: Failed" in err
    assert "R-2: must requirement verified by test has no test" in err


@pytest.mark.parametrize(
    "content",
    [
        "exceptions: [{id: R-1}]",
        "exceptions: [{id: R-1, reason: a}, {id: R-1, reason: b}]",
        "exceptions: R-1",
        "- R-1",
    ],
)
def test_an_unreadable_exceptions_file_fails_every_rule(tmp_path, capsys, content):
    (tmp_path / "exceptions.yaml").write_text(content, encoding="utf-8")
    (tmp_path / "requirements.yaml").write_text(yaml.safe_dump({"requirements": [requirement("R-1")]}), "utf-8")
    options = ["--requirements", "requirements.yaml", "--exceptions", "exceptions.yaml", "--out", "reports"]
    code = vcrm.main([option if option.startswith("--") else str(tmp_path / option) for option in options])
    assert code == 1
    assert "unreadable baseline or exceptions" in capsys.readouterr().err


def test_report_lists_the_accepted_exceptions_in_teal(run, tmp_path):
    report = tmp_path / "verification-report.md"
    baseline = {"requirements": [requirement("R-1"), requirement("R-2")]}
    evidence = {"tests/unit/test_a.py::test_one": {"requirements": ["R-1", "R-2"], "outcome": "passed"}}
    run(baseline, evidence, "--report", str(report), exceptions=[exception("R-2", "why | not")])
    text = report.read_text(encoding="utf-8")
    assert "`scripts/vcrm.py --fail-on complete`" in text
    rows = section(text, "## Accepted exceptions { .v2 }")
    assert '| <span class="v2">R-2</span> | <span class="v2">why \\| not</span> |' in rows
    run(baseline, evidence, "--report", str(report), exceptions=[])
    assert "None: every must requirement has to be verified.\n{ .v2 }\n" in report.read_text(encoding="utf-8")


def test_each_exception_of_the_repository_names_an_active_must_requirement():
    # Whether the requirement is still not Passed is checked by the gate itself, from the test run of the job.
    baseline = yaml.safe_load((ROOT / "requirements" / "requirements.yaml").read_text(encoding="utf-8"))
    musts = {req["id"] for req in baseline["requirements"] if req["priority"] == "M" and req["status"] != "removed"}
    exceptions = vcrm.load_exceptions(ROOT / vcrm.EXCEPTIONS_FILE)
    assert set(exceptions) <= musts


def test_ci_runs_the_gate_complete():
    workflow = (ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
    assert "python scripts/vcrm.py --fail-on complete" in workflow
