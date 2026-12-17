"""Generate the verification matrix (VCRM) from the requirements and the test evidence (plan step F7).

    python scripts/vcrm.py                       write reports/vcrm.md and reports/vcrm.csv
    python scripts/vcrm.py --summary FILE        also append the Markdown matrix to FILE ($GITHUB_STEP_SUMMARY in CI)
    python scripts/vcrm.py --fail-on coverage    stricter exit rule, see below
    python scripts/vcrm.py --fail-on complete    gate of continuous integration (plan step X10), see below
    python scripts/vcrm.py --report FILE         also write the verification report of step J3 to FILE
    python scripts/vcrm.py --report docs/verification-report.md --without-results
                                                 write the committed version of the report, without test results

Inputs: the requirements baseline (requirements/requirements.yaml, plan step C1) and the evidence file written by
`pytest --req-evidence=reports/evidence.json` (tests/conftest.py). Columns follow the four blocks of the course
matrix (matriz_vcrm_is_ejemplo.xlsx): identification and traceability, verification strategy, planning and
criteria, closure and evidence. Validation activities are listed apart: verifying is not validating.

Status of a requirement whose method is test, computed from the tests that carry its identifier:
    Passed        at least one test, all passed
    Failed        at least one test failed
    In progress   no test failed, at least one was skipped
    No evidence   no test carries its identifier
Status of the other methods (analysis, inspection, demonstration) and of validation activities: written by a
member in the baseline (verification.status: pending | in_progress | passed | failed); passed or failed needs
verification.evidence (the report, review or pull request that proves it).

Exit code 1 when the rule chosen with --fail-on is broken:
    consistency (default)  unreadable baseline, duplicate identifier, test citing an unknown identifier,
                           status passed or failed without evidence, any requirement Failed (a validation
                           activity marked failed, such as a rejected hypothesis, is reported, not an error)
    coverage               consistency, and every must requirement verified by test has at least one test
    complete               coverage, and every must requirement is Passed unless it is an accepted exception
                           (final verification, steps J3 and X10)
Without a baseline in the repository the matrix only lists the evidence, and the exit code is 0.

Accepted exceptions (requirements/verification-exceptions.yaml, plan step X10): a must requirement listed there with
its reason may stay not Passed under `complete`. The list must stay true: an exception that names an unknown,
removed, should or could requirement, or a requirement that is Passed, breaks the rule `complete`; an exception
never hides a Failed requirement (consistency) nor a must requirement verified by test without any test (coverage).

The verification report (plan step J3, docs/verification-report.md) lists every must requirement with its status
and its evidence (the files of its passing tests and the run, or the evidence recorded in the baseline), then every
requirement not verified with its reason (verification.observations of the baseline), then the accepted exceptions.
The docs workflow writes it with the results of a test run before every build of the site; the committed version
has no test results. Writing the report never changes the exit code: the gate is the rule chosen with --fail-on.
"""

from __future__ import annotations

import argparse
import csv
import datetime
import json
import os
import platform
import sys
from dataclasses import dataclass, field
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
METHODS = {
    "test": "Test (T)",
    "analysis": "Analysis (A)",
    "inspection": "Inspection (I)",
    "demonstration": "Demonstration (D)",
}
MANUAL = {"pending": "Pending", "in_progress": "In progress", "passed": "Passed", "failed": "Failed"}
STATUSES = ("Passed", "In progress", "Pending", "No evidence", "Failed")
LEVELS = ("consistency", "coverage", "complete")
REPOSITORY = "https://github.com/TSP-UC3M/digital-thread-copilot"
NOT_RUN = "Not run here"
NO_RUN_LABEL = "not run in this version of the page; the published site shows those of the last run on `main`"
NO_REASON = "**No reason recorded in the baseline**"
V2 = "{ .v2 }"  # last line of a paragraph added for version 2 (decision V2-TEAL, attr_list)
EXCEPTIONS_FILE = "requirements/verification-exceptions.yaml"
COLUMNS = (
    "ID",
    "Subsystem",
    "Requirement",
    "Parent",
    "Method",
    "Status",
    "Lifecycle phase",
    "Acceptance criterion",
    "Plan / procedure",
    "Environment",
    "Evidence",
    "Observations",
)


@dataclass
class Row:
    """One line of the matrix: a requirement or a validation activity."""

    values: dict[str, str]
    priority: str = ""
    tests: dict[str, str] = field(default_factory=dict)

    @property
    def status(self) -> str:
        return self.values["Status"]


@dataclass
class Matrix:
    requirements: list[Row]
    validation: list[Row]
    removed: list[str]
    unlinked_tests: list[str]
    unknown: dict[str, list[str]]
    errors: list[str]
    baseline_found: bool
    tests_total: int = 0
    exceptions: dict[str, str] = field(default_factory=dict)


def ci_run() -> tuple[str, str]:
    """Environment and evidence link of the current run (GitHub Actions or local)."""
    python = f"Python {platform.python_version()}"
    if os.environ.get("GITHUB_RUN_ID"):
        runner = os.environ.get("RUNNER_OS", "runner")
        url = "{}/{}/actions/runs/{}".format(
            os.environ.get("GITHUB_SERVER_URL", "https://github.com"),
            os.environ.get("GITHUB_REPOSITORY", ""),
            os.environ["GITHUB_RUN_ID"],
        )
        return f"GitHub Actions, {runner}, {python}", f"[CI run {os.environ['GITHUB_RUN_ID']}]({url})"
    return f"Local run, {platform.system()}, {python}", "Local run (reports/evidence.json)"


def test_status(tests: dict[str, str]) -> str:
    if not tests:
        return "No evidence"
    outcomes = set(tests.values())
    if "failed" in outcomes:
        return "Failed"
    if outcomes == {"passed"}:
        return "Passed"
    return "In progress"


def manual_status(entry: dict, where: str, errors: list[str]) -> str:
    raw = entry.get("status", "pending")
    if raw not in MANUAL:
        errors.append(f"{where}: unknown status '{raw}' (expected one of {', '.join(MANUAL)})")
        return "Pending"
    if raw in ("passed", "failed") and not str(entry.get("evidence", "")).strip():
        errors.append(f"{where}: status '{raw}' without evidence")
    return MANUAL[raw]


def joined(value) -> str:
    if isinstance(value, list):
        return ", ".join(str(v) for v in value)
    return "" if value is None else str(value)


def build(baseline: dict | None, evidence: dict[str, dict], exceptions: dict[str, str] | None = None) -> Matrix:
    environment, run_link = ci_run()
    errors: list[str] = []
    rows: list[Row] = []
    removed: list[str] = []
    known: set[str] = set()
    entries = (baseline or {}).get("requirements") or []
    if baseline is not None and not isinstance(entries, list):
        errors.append("baseline: 'requirements' is not a list")
        entries = []

    for index, req in enumerate(entries):
        rid = str(req.get("id", "")).strip() if isinstance(req, dict) else ""
        if not rid:
            errors.append(f"requirement number {index + 1}: no identifier")
            continue
        if rid in known:
            errors.append(f"{rid}: duplicate identifier")
        known.add(rid)
        if req.get("status") == "removed":
            removed.append(rid)
            continue
        ver = req.get("verification") or {}
        method = ver.get("method", "")
        if method not in METHODS:
            errors.append(f"{rid}: unknown verification method '{method}'")
        tests = {node: ev["outcome"] for node, ev in evidence.items() if rid in ev.get("requirements", [])}
        if method == "test":
            status = test_status(tests)
            passed = sum(outcome == "passed" for outcome in tests.values())
            procedure = f"{len(tests)} test(s): {passed} passed" if tests else joined(req.get("plan_steps"))
            env, proof = (environment, run_link) if tests else (ver.get("environment", ""), "")
            phase = ver.get("phase", "Integration (CI)")
        else:
            status = manual_status(ver, rid, errors)
            procedure = ver.get("procedure") or joined(req.get("plan_steps"))
            env, proof = ver.get("environment", ""), ver.get("evidence", "")
            phase = ver.get("phase", "To plan")
        values = {
            "ID": rid,
            "Subsystem": req.get("module", ""),
            "Requirement": req.get("text", ""),
            "Parent": joined(req.get("parent") or req.get("traces_to")),
            "Method": METHODS.get(method, method),
            "Status": status,
            "Lifecycle phase": phase,
            "Acceptance criterion": ver.get("criterion", ""),
            "Plan / procedure": procedure,
            "Environment": env,
            "Evidence": proof,
            "Observations": ver.get("observations", ""),
        }
        rows.append(Row(values=values, priority=str(req.get("priority", "")), tests=tests))

    validation: list[Row] = []
    for act in (baseline or {}).get("validation_activities") or []:
        aid = str(act.get("id", "")).strip()
        if not aid:
            errors.append("validation activity without identifier")
            continue
        if aid in known:
            errors.append(f"{aid}: duplicate identifier")
        known.add(aid)
        method = act.get("method", "")
        if method not in METHODS:
            errors.append(f"{aid}: unknown validation method '{method}'")
        values = {
            "ID": aid,
            "Subsystem": "Validation",
            "Requirement": act.get("need", ""),
            "Parent": joined(act.get("traces_to")),
            "Method": METHODS.get(method, method),
            "Status": manual_status(act, aid, errors),
            "Lifecycle phase": act.get("phase", "Validation"),
            "Acceptance criterion": act.get("criterion", ""),
            "Plan / procedure": act.get("activity", "")
            + (f" ({joined(act.get('plan_steps'))})" if act.get("plan_steps") else ""),
            "Environment": act.get("environment", ""),
            "Evidence": act.get("evidence", ""),
            "Observations": act.get("observations", ""),
        }
        validation.append(Row(values=values))

    unknown: dict[str, list[str]] = {}
    unlinked: list[str] = []
    for node, ev in sorted(evidence.items()):
        ids = ev.get("requirements", [])
        if not ids:
            unlinked.append(node)
        for rid in ids:
            if baseline is not None and (rid not in known or rid in removed):
                unknown.setdefault(rid, []).append(node)
    for rid, nodes in unknown.items():
        errors.append(f"{rid}: cited by {len(nodes)} test(s) but not an active requirement of the baseline")
    # A failed validation activity (for example a rejected hypothesis) is a result to report, not a defect.
    for row in rows:
        if row.status == "Failed":
            errors.append(f"{row.values['ID']}: Failed")
    found = baseline is not None
    return Matrix(rows, validation, removed, unlinked, unknown, errors, found, len(evidence), dict(exceptions or {}))


def violations(matrix: Matrix, level: str) -> list[str]:
    found = list(matrix.errors)
    musts = [row for row in matrix.requirements if row.priority == "M"]
    if level in ("coverage", "complete"):
        found += [
            f"{r.values['ID']}: must requirement verified by test has no test"
            for r in musts
            if r.values["Method"] == METHODS["test"] and not r.tests
        ]
    if level == "complete":
        found += [
            f"{r.values['ID']}: must requirement not Passed ({r.status}) and not an accepted exception"
            for r in musts
            if r.status != "Passed" and r.values["ID"] not in matrix.exceptions
        ]
        found += exception_problems(matrix)
    return found


def exception_problems(matrix: Matrix) -> list[str]:
    """Accepted exceptions that are no longer true: each must name an active must requirement that is not Passed."""
    rows = {row.values["ID"]: row for row in matrix.requirements}
    problems = []
    for rid in matrix.exceptions:
        row = rows.get(rid)
        if row is None:
            problems.append(f"{rid}: accepted exception for an unknown or removed requirement ({EXCEPTIONS_FILE})")
        elif row.priority != "M":
            problems.append(f"{rid}: accepted exception for a requirement that is not a must ({EXCEPTIONS_FILE})")
        elif row.status == "Passed":
            problems.append(f"{rid}: Passed, remove its accepted exception from {EXCEPTIONS_FILE}")
    return problems


def cell(text: str) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ")


def to_markdown(matrix: Matrix, level: str) -> str:
    lines = ["## Verification matrix (VCRM)", ""]
    if not matrix.baseline_found:
        lines += [
            "No requirements baseline in the repository yet (`requirements/requirements.yaml`, plan step C1).",
            f"Tests run: {matrix.tests_total}, of which {matrix.tests_total - len(matrix.unlinked_tests)} "
            "carry a requirement identifier. The matrix is filled when the baseline is added.",
            "",
        ]
        return "\n".join(lines) + "\n"
    rows = matrix.requirements
    counts = {s: sum(r.status == s for r in rows) for s in STATUSES}
    share = f"{100 * counts['Passed'] / len(rows):.0f} %" if rows else "n/a"
    lines += [
        "| Requirements | Passed | In progress | Pending | No evidence | Failed | Compliance |",
        "|---:|---:|---:|---:|---:|---:|---:|",
        f"| {len(rows)} | {counts['Passed']} | {counts['In progress']} | {counts['Pending']} "
        f"| {counts['No evidence']} | {counts['Failed']} | {share} |",
        "",
        f"Removed requirements, not listed: {len(matrix.removed)}. Exit rule: `{level}`.",
        "",
        f"Accepted exceptions ({EXCEPTIONS_FILE}): {', '.join(matrix.exceptions) or 'none'}.",
        "",
        "| ID | Parent | Method | Tests (passed/total) | Status | Acceptance criterion |",
        "|---|---|---|---|---|---|",
    ]
    for r in rows:
        v = r.values
        tests = (
            f"{sum(o == 'passed' for o in r.tests.values())}/{len(r.tests)}"
            if v["Method"] == METHODS["test"]
            else "n/a"
        )
        status = f"**{v['Status']}**" if v["Status"] in ("Failed", "No evidence") else v["Status"]
        criterion = cell(v["Acceptance criterion"])
        lines.append(f"| {v['ID']} | {cell(v['Parent'])} | {v['Method']} | {tests} | {status} | {criterion} |")
    if matrix.validation:
        lines += [
            "",
            "### Validation activities",
            "",
            "Validation checks the need (the hypothesis, the users), not the specification.",
            "",
            "| ID | Need | Method | Acceptance criterion | Status | Evidence |",
            "|---|---|---|---|---|---|",
        ]
        for r in matrix.validation:
            v = r.values
            lines.append(
                f"| {v['ID']} | {cell(v['Requirement'])} | {v['Method']} | {cell(v['Acceptance criterion'])} "
                f"| {v['Status']} | {cell(v['Evidence'])} |"
            )
    lines += [
        "",
        "<details><summary>Full matrix (12 columns of the course template)</summary>",
        "",
        "| " + " | ".join(COLUMNS) + " |",
        "|" + "---|" * len(COLUMNS),
    ]
    lines += ["| " + " | ".join(cell(r.values[c]) for c in COLUMNS) + " |" for r in rows + matrix.validation]
    lines += ["", "</details>"]
    failing = [f"- `{node}` ({r.values['ID']})" for r in rows for node, o in r.tests.items() if o == "failed"]
    if failing:
        lines += ["", "### Failing tests", "", *failing]
    if matrix.unknown:
        lines += ["", "### Tests citing an unknown or removed requirement", ""]
        lines += [f"- `{node}` cites {rid}" for rid, nodes in matrix.unknown.items() for node in nodes]
    lines += ["", f"Tests not linked to any requirement: {len(matrix.unlinked_tests)}."]
    return "\n".join(lines) + "\n"


def test_links(tests: dict[str, str], ref: str) -> str:
    """Files of the passing tests, each linked to its source at ref, with the number of passing tests in it."""
    files: dict[str, int] = {}
    for node, outcome in sorted(tests.items()):
        if outcome == "passed":
            path = node.split("::")[0]
            files[path] = files.get(path, 0) + 1
    links = [f"[{Path(path).name}]({REPOSITORY}/blob/{ref}/{path}) ({count})" for path, count in files.items()]
    return "<br>".join(links)


def report_run() -> tuple[str, str]:
    """Label of the current test run and Git reference of the test files (GitHub Actions or local)."""
    when = datetime.datetime.now(datetime.UTC).strftime("%Y-%m-%d %H:%M UTC")
    sha = os.environ.get("GITHUB_SHA", "")
    if os.environ.get("GITHUB_RUN_ID") and sha:
        return f"{ci_run()[1]}, commit `{sha[:7]}`, {when}", sha
    return f"local run of {when}", "main"


def to_report(matrix: Matrix, label: str, ref: str | None) -> str:
    """Verification report of step J3; ref is the Git reference of the test files, None for the page without results."""
    results = ref is not None

    def by_test(row: Row) -> bool:
        return row.values["Method"] == METHODS["test"]

    def status(row: Row) -> str:
        return row.status if results or not by_test(row) else NOT_RUN

    def evidence(row: Row) -> str:
        if not by_test(row):
            return cell(row.values["Evidence"]) or "-"
        if not results:
            return NOT_RUN
        links = test_links(row.tests, ref)
        return f"{links}<br>{row.values['Evidence']}" if links else "-"

    def reason(row: Row) -> str:
        return cell(row.values["Observations"]) or NO_REASON

    musts = [row for row in matrix.requirements if row.priority == "M"]
    others = [row for row in matrix.requirements if row.priority != "M"]
    manual = [row for row in musts if not by_test(row)]
    if results:
        missing = [row for row in musts if row.status != "Passed"]
    else:
        missing = [row for row in manual if row.status != "Passed"]
    lines = [
        "# Verification report",
        "",
        "This page is generated by `scripts/vcrm.py --report`; do not edit it by hand. It is the final verification",
        "of the project (plan step J3): each must requirement of the [requirements](03-requirements.md) with its",
        "status and the evidence that verifies it, then each requirement not verified with its reason. A requirement",
        "verified by test is verified when all the tests that carry its identifier pass in the run below; a",
        "requirement verified by analysis, inspection or demonstration is verified when a member has recorded the",
        "evidence in `requirements/requirements.yaml`. The [traceability matrix](traceability.md) links each",
        "requirement to its objectives, decision records and components.",
        "",
        "The gate of continuous integration is `scripts/vcrm.py --fail-on complete`: a pull request fails as soon as",
        "a must requirement is not verified, unless it is listed with its reason in",
        f"`{EXCEPTIONS_FILE}` (section [Accepted exceptions](#accepted-exceptions)).",
        V2,
        "",
        f"Test results: {label}.",
        "",
        "## Summary",
        "",
    ]
    if results:
        verified = len(musts) - len(missing)
        share = f"{100 * verified / len(musts):.0f} %" if musts else "n/a"
        lines += [
            "| Must requirements | Verified | Not verified | Verified share |",
            "| ---: | ---: | ---: | ---: |",
            f"| {len(musts)} | {verified} | {len(missing)} | {share} |",
        ]
    else:
        lines.append(
            f"Must requirements: {len(musts)}, of which {len(musts) - len(manual)} verified by test (results on the "
            f"published site) and {len(manual)} by analysis, inspection or demonstration."
        )
    lines += [
        "",
        "## Must requirements",
        "",
        "| ID | Requirement | Method | Status | Evidence |",
        "| --- | --- | --- | --- | --- |",
    ]
    lines += [
        f"| {row.values['ID']} | {cell(row.values['Requirement'])} | {row.values['Method']} | {status(row)} "
        f"| {evidence(row)} |"
        for row in musts
    ]
    lines += ["", "## Must requirements not verified", ""]
    if not results:
        lines += [
            "Requirements verified by test are listed here on the published site only, from the results of its run.",
            "",
        ]
    if missing:
        lines += ["| ID | Method | Status | Reason |", "| --- | --- | --- | --- |"]
        lines += [f"| {row.values['ID']} | {row.values['Method']} | {row.status} | {reason(row)} |" for row in missing]
    else:
        lines.append("None.")
    if others:
        lines += [
            "",
            "## Other requirements",
            "",
            "Should and could requirements, listed for completeness; they are not part of the final verification.",
            "",
            "| ID | Priority | Method | Status | Observations |",
            "| --- | --- | --- | --- | --- |",
        ]
        lines += [
            f"| {row.values['ID']} | {row.priority} | {row.values['Method']} | {status(row)} "
            f"| {cell(row.values['Observations']) or '-'} |"
            for row in others
        ]
    if matrix.validation:
        lines += [
            "",
            "## Validation activities",
            "",
            "Validation checks the need (the hypothesis, the users), not the specification.",
            "",
            "| ID | Method | Status | Evidence | Observations |",
            "| --- | --- | --- | --- | --- |",
        ]
        lines += [
            f"| {row.values['ID']} | {row.values['Method']} | {row.status} | {cell(row.values['Evidence']) or '-'} "
            f"| {cell(row.values['Observations']) or '-'} |"
            for row in matrix.validation
        ]
    if matrix.errors:
        lines += ["", "## Problems found by the matrix", ""]
        lines += [f"- {cell(problem)}" for problem in matrix.errors]
    lines += ["", "## Accepted exceptions { .v2 }", ""]
    if matrix.exceptions:
        lines += [
            "Must requirements that may stay not verified without failing the gate, with their reason.",
            V2,
            "",
            f"| {v2('ID')} | {v2('Reason')} |",
            "| --- | --- |",
        ]
        lines += [f"| {v2(rid)} | {v2(cell(why))} |" for rid, why in matrix.exceptions.items()]
    else:
        lines += ["None: every must requirement has to be verified.", V2]
    lines += [
        "",
        "## Rehearsal on a clean machine (step J5)",
        "",
        "By the fallback rule of block J, this report and the rehearsal on a clean machine form one piece of final",
        "verification. The log of the rehearsals is on the page",
        "[Rehearsal on a clean machine](process/rehearsal-clean-machine.md).",
    ]
    return "\n".join(lines) + "\n"


def v2(text: str) -> str:
    """Text added for version 2 inside a table cell (decision V2-TEAL)."""
    return f'<span class="v2">{text}</span>'


def write_csv(matrix: Matrix, path: Path) -> None:
    # utf-8-sig so that spreadsheet programs read the accents; one row per requirement or activity.
    with path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS)
        writer.writeheader()
        for row in matrix.requirements + matrix.validation:
            writer.writerow(row.values)


def load(path: Path) -> dict | None:
    if not path.exists():
        return None
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"{path}: expected a mapping at the top level")
    return data


def load_exceptions(path: Path) -> dict[str, str]:
    """Accepted exceptions of the rule `complete`, by identifier; none when the file does not exist."""
    if not path.exists():
        return {}
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    entries = data.get("exceptions") if isinstance(data, dict) else None
    if not isinstance(entries, list):
        raise ValueError(f"{path}: expected a mapping with an 'exceptions' list")
    found: dict[str, str] = {}
    for index, entry in enumerate(entries):
        rid = str(entry.get("id", "")).strip() if isinstance(entry, dict) else ""
        reason = str(entry.get("reason", "") or "").strip() if isinstance(entry, dict) else ""
        if not rid or not reason:
            raise ValueError(f"{path}: exception number {index + 1} needs an id and a reason")
        if rid in found:
            raise ValueError(f"{path}: {rid} listed twice")
        found[rid] = reason
    return found


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--requirements", type=Path, default=ROOT / "requirements" / "requirements.yaml")
    parser.add_argument("--evidence", type=Path, default=ROOT / "reports" / "evidence.json")
    parser.add_argument("--out", type=Path, default=ROOT / "reports", help="folder of vcrm.md and vcrm.csv")
    parser.add_argument("--summary", type=Path, help="append the Markdown matrix to this file")
    parser.add_argument("--fail-on", choices=LEVELS, default="consistency")
    parser.add_argument(
        "--exceptions",
        type=Path,
        default=ROOT / EXCEPTIONS_FILE,
        help="accepted exceptions of the rule complete (must requirements that may stay not verified)",
    )
    parser.add_argument("--report", type=Path, help="write the verification report of step J3 to this file")
    parser.add_argument(
        "--without-results", action="store_true", help="write the report without test results (committed version)"
    )
    args = parser.parse_args(argv)

    try:
        baseline = load(args.requirements)
        exceptions = load_exceptions(args.exceptions)
    except (ValueError, yaml.YAMLError) as error:
        print(f"VCRM: unreadable baseline or exceptions: {error}", file=sys.stderr)
        return 1
    evidence = json.loads(args.evidence.read_text(encoding="utf-8")) if args.evidence.exists() else {}
    matrix = build(baseline, evidence, exceptions)
    markdown = to_markdown(matrix, args.fail_on)

    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "vcrm.md").write_text(markdown, encoding="utf-8")
    write_csv(matrix, args.out / "vcrm.csv")
    if args.summary:
        with args.summary.open("a", encoding="utf-8") as handle:
            handle.write(markdown)
    print(markdown)
    if args.report:
        label, ref = (NO_RUN_LABEL, None) if args.without_results else report_run()
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(to_report(matrix, label, ref), encoding="utf-8", newline="\n")
        print(f"Wrote {args.report}")

    found = violations(matrix, args.fail_on)
    for problem in found:
        print(f"VCRM: {problem}", file=sys.stderr)
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
