"""Generate docs/traceability.md: objectives, requirements, decision records, components, tests, last result (step F7).

    python scripts/traceability.py                   write the page without test results (the committed version)
    python scripts/traceability.py --evidence FILE   write it with the results of a test run (docs workflow)
    python scripts/traceability.py --check           exit 1 if the committed page is out of date

The docs workflow regenerates the page with the results of a test run before every build of the site, so the
published page is always current; the committed version is the same page without results.

Sources: requirements/requirements.yaml (objectives, requirements, validation activities), the decision records of
docs/adr/ (identifiers cited in their text, ranges such as "FR-TOOL-01 to FR-TOOL-05" included), the matrix
"Components and requirements" of docs/02-architecture.md, and the tests marked @pytest.mark.req, read from the source
of tests/ without running them. With --evidence (written by `pytest --req-evidence`), the last result of each
requirement is computed by scripts/vcrm.py, so the page and the verification matrix always agree.
"""

from __future__ import annotations

import argparse
import ast
import datetime
import json
import os
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
import vcrm  # noqa: E402  (scripts/ is not a package)

SOURCE = ROOT / "requirements" / "requirements.yaml"
PAGE = ROOT / "docs" / "traceability.md"
OBJECTIVES = ("OE1", "OE2", "OE3", "OE4", "OE5")
PRIORITIES = {"M": "Must", "S": "Should", "C": "Could"}
IDENTIFIER = re.compile(r"\b(N?FR-[A-Z]+)-(\d{2})(?:\s+to\s+\1-(\d{2}))?")
NOT_RUN = "Not run here"
NO_RUN_LABEL = "not run in this version of the page; the published site shows those of the last run on `main`"


def identifiers(text: str) -> list[str]:
    """Requirement identifiers cited in a text, with ranges expanded, in order of first appearance."""
    found: list[str] = []
    for prefix, first, last in IDENTIFIER.findall(text):
        for number in range(int(first), int(last or first) + 1):
            rid = f"{prefix}-{number:02d}"
            if rid not in found:
                found.append(rid)
    return found


def adr_citations(adr_dir: Path) -> dict[str, list[tuple[str, str]]]:
    """Requirement identifier -> decision records citing it, as (ADR-nnnn, file name)."""
    cited: dict[str, list[tuple[str, str]]] = {}
    for path in sorted(adr_dir.glob("[0-9][0-9][0-9][0-9]-*.md")):
        if path.name.endswith((".fr.md", ".es.md")):
            continue  # translations of a record (ADR-0019) cite the same identifiers
        for rid in identifiers(path.read_text(encoding="utf-8")):
            cited.setdefault(rid, []).append((f"ADR-{path.name[:4]}", path.name))
    return cited


def components(architecture: Path) -> dict[str, list[str]]:
    """Requirement identifier -> components marked in the matrix "Components and requirements"."""
    lines = architecture.read_text(encoding="utf-8").splitlines()
    try:
        start = lines.index("## Components and requirements")
    except ValueError:
        return {}
    rows = []
    for line in lines[start + 1 :]:
        if line.startswith("## "):
            break
        if line.startswith("|"):
            rows.append([cell.strip() for cell in line.strip().strip("|").split("|")])
    if len(rows) < 2:
        return {}
    names = rows[0][1:]
    result: dict[str, list[str]] = {}
    for cells in rows[2:]:
        marked = [name for name, mark in zip(names, cells[1:], strict=False) if mark.lower() == "x"]
        for rid in identifiers(cells[0]):
            result.setdefault(rid, [])
            result[rid] += [name for name in marked if name not in result[rid]]
    return result


def _req_ids(decorator: ast.expr) -> list[str]:
    if not (isinstance(decorator, ast.Call) and isinstance(decorator.func, ast.Attribute)):
        return []
    if decorator.func.attr != "req":
        return []
    return [arg.value for arg in decorator.args if isinstance(arg, ast.Constant) and isinstance(arg.value, str)]


def marked_tests(tests_dir: Path) -> dict[str, list[str]]:
    """Requirement identifier -> tests that carry it (file::function), read from the source without running them."""
    found: dict[str, list[str]] = {}
    for path in sorted(tests_dir.rglob("test_*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        where = path.relative_to(ROOT).as_posix()
        scopes: list[tuple[str, ast.AST]] = [("", tree)]
        while scopes:
            prefix, scope = scopes.pop(0)
            for node in getattr(scope, "body", []):
                if isinstance(node, ast.ClassDef):
                    inherited = [rid for d in node.decorator_list for rid in _req_ids(d)]
                    scopes.append((f"{prefix}{node.name}::", node))
                    for rid in inherited:
                        found.setdefault(rid, []).append(f"{where}::{prefix}{node.name}")
                elif isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef) and node.name.startswith("test"):
                    for rid in (rid for d in node.decorator_list for rid in _req_ids(d)):
                        found.setdefault(rid, []).append(f"{where}::{prefix}{node.name}")
    return found


def cell(text: object) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ").strip()


def build(baseline: dict, evidence: dict[str, dict] | None, run: str) -> str:
    matrix = vcrm.build(baseline, evidence or {})
    status = {row.values["ID"]: row for row in matrix.requirements + matrix.validation}
    active = [r for r in baseline["requirements"] if r["status"] != "removed"]
    activities = baseline.get("validation_activities") or []
    adrs = adr_citations(ROOT / "docs" / "adr")
    parts = components(ROOT / "docs" / "02-architecture.md")
    tests = marked_tests(ROOT / "tests")

    lines = [
        "# Traceability matrix",
        "",
        "This page is generated by `scripts/traceability.py`; do not edit it by hand. It links each objective to its",
        "requirements, and each requirement to the decision records that cite it, the components of the",
        "[architecture](02-architecture.md) that implement it, the tests that carry its identifier and their last",
        "result. Requirements: [Requirements](03-requirements.md). Decision records: [Decisions](adr/index.md).",
        "Continuous integration fails when a must requirement verified by test has no test, or when a test cites an",
        "unknown identifier (`scripts/vcrm.py --fail-on coverage`). A placeholder test (`tests/unit/planned/`) is",
        "skipped: its requirement shows In progress until the feature is built.",
        "",
        f"Last test results: {run}.",
        "",
        "## Objectives and requirements",
        "",
        "| Objective | Requirements | Validation activities |",
        "| --- | --- | --- |",
    ]
    for objective in OBJECTIVES:
        reqs = [r["id"] for r in active if objective in r["traces_to"]]
        vals = [v["id"] for v in activities if objective in v["traces_to"]]
        lines.append(f"| {objective} | {', '.join(reqs) or '-'} | {', '.join(vals) or '-'} |")

    lines += [
        "",
        "## Requirements",
        "",
        "| ID | Objectives | Priority | Method | Decision records | Components | Tests | Last result |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for r in active:
        rid = r["id"]
        method = r["verification"]["method"]
        records = ", ".join(f"[{name}](adr/{file})" for name, file in adrs.get(rid, [])) or "-"
        result = status[rid].status if (method != "test" or evidence is not None) else NOT_RUN
        marked = "<br>".join(f"`{test}`" for test in tests.get(rid, [])) or "-"
        lines.append(
            f"| {rid} | {', '.join(r['traces_to'])} | {PRIORITIES[r['priority']]} | {method} | {records} "
            f"| {', '.join(parts.get(rid, [])) or '-'} | {marked} | {cell(result)} |"
        )

    lines += [
        "",
        "## Validation activities",
        "",
        "| ID | Objectives | Method | Status |",
        "| --- | --- | --- | --- |",
    ]
    lines += [
        f"| {v['id']} | {', '.join(v['traces_to'])} | {v['method']} | {status[v['id']].status} |" for v in activities
    ]

    known = {r["id"] for r in active}
    removed = {r["id"] for r in baseline["requirements"] if r["status"] == "removed"}
    cited = set(adrs) | set(parts) | set(tests)
    unknown = sorted(cited - known)
    if unknown:
        lines += ["", "## Identifiers cited but not in force", ""]
        for rid in unknown:
            where = [name for name, _ in adrs.get(rid, [])]
            where += ["architecture matrix"] if rid in parts else []
            where += [f"`{test}`" for test in tests.get(rid, [])]
            state = "removed" if rid in removed else "not in the baseline"
            lines.append(f"- {rid} ({state}): {', '.join(where)}")
    return "\n".join(lines) + "\n"


def run_label() -> str:
    sha = os.environ.get("GITHUB_SHA", "")
    when = datetime.datetime.now(datetime.UTC).strftime("%Y-%m-%d %H:%M UTC")
    return f"run of {when}" + (f", commit `{sha[:7]}`" if sha else ", local run")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--evidence", type=Path, help="evidence file written by pytest --req-evidence")
    parser.add_argument("--check", action="store_true", help="exit 1 if the committed page is out of date")
    parser.add_argument("--out", type=Path, default=PAGE)
    args = parser.parse_args(argv)

    baseline = yaml.safe_load(SOURCE.read_text(encoding="utf-8"))
    if args.evidence:
        evidence = json.loads(args.evidence.read_text(encoding="utf-8")) if args.evidence.exists() else {}
        content = build(baseline, evidence, run_label())
    else:
        content = build(baseline, None, NO_RUN_LABEL)

    if args.check:
        current = args.out.read_text(encoding="utf-8") if args.out.exists() else ""
        if current != content:
            print(f"{args.out} is out of date: run python scripts/traceability.py")
            return 1
        print(f"{args.out} is up to date")
        return 0
    args.out.write_text(content, encoding="utf-8", newline="\n")
    print(f"Wrote {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
