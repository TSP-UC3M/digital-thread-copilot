"""Run the test files in parallel processes and join their results.

    python scripts/run_tests.py unit                       unit tests with the coverage threshold, coverage.xml
    python scripts/run_tests.py functional                 functional tests
    python scripts/run_tests.py all                        both; the coverage is the one of the unit tests
    options: --evidence FILE   requirement evidence of every test (tests/conftest.py), for scripts/vcrm.py
             --junit FILE      JUnit report
             --processes N     default: number of processors

Every test runs with all its checks, as with one `pytest` command; only the order changes. The files are cut into
groups, one `pytest` process each. The run fails when a group fails, when a test file reported no result (so that no
file can be left out silently) or when the coverage is under the threshold of pyproject.toml.
"""

import argparse
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import time
import xml.etree.ElementTree as ElementTree
from concurrent.futures import ThreadPoolExecutor

ROOT = pathlib.Path(__file__).resolve().parents[1]
FOLDERS = {"unit": ["tests/unit"], "functional": ["tests/functional"], "all": ["tests/unit", "tests/functional"]}

SLOW = (
    "tests/unit/test_eval_case_study.py",
    "tests/unit/test_plant_data.py",
    "tests/unit/test_eval_metrics_harness.py",
    "tests/unit/test_eval_analysis_v3.py",
)
"""The slowest unit test files: each has its own process and starts first. A name that no longer exists is ignored."""


PARSER_WARM_UP = """
import pathlib, sys, sysmlpy
for name in sys.argv[1:]:
    sysmlpy.loads(pathlib.Path(name).read_text(encoding="utf-8"))
"""
PARSER_CACHE_CHECK = "import sys; from sysmlpy import dfa_cache; sys.exit(not dfa_cache.load_dfa_cache())"


def warm_up_parser(root: pathlib.Path = ROOT) -> bool:
    """Parse the small SysML models once, and return whether another process can reuse what the parser learned.

    sysmlpy learns the grammar while it parses and keeps what it learned in the cache folder of the user. On a new
    machine each group would learn it again, slowly since the coverage is measured. On the Windows runner of GitHub
    the cache does not work: the files are then cut into fewer groups. A failure here costs time only.
    """
    models = sorted((root / "data").glob("*/model/*.sysml"), key=lambda path: path.stat().st_size)
    small = [str(path) for path in models if path.stat().st_size < 100_000]
    if not small:
        return True
    steps = ([PARSER_WARM_UP, *small], [PARSER_CACHE_CHECK])
    return all([subprocess.run([sys.executable, "-c", *step], cwd=root, check=False).returncode == 0 for step in steps])


def find_files(folders: list[str], root: pathlib.Path = ROOT) -> list[str]:
    """Return the test files of the folders, relative to the root: the names that pytest collects by default."""
    found = {path for folder in folders for name in ("test_*.py", "*_test.py") for path in (root / folder).rglob(name)}
    return sorted(path.relative_to(root).as_posix() for path in found)


def make_groups(files: list[str], processes: int, shared_cache: bool = True) -> list[list[str]]:
    """Cut the files into groups: a slow or functional file alone, the others spread over 4 groups per process.

    Without a shared cache of the parser every group learns the grammar again, so there is about one group per
    process: the slowest file alone, the others spread over the other processes. A group never mixes unit and
    functional tests, because the coverage is measured on the unit tests only.
    """
    slow = [name for name in SLOW if name in files]
    first = slow if shared_cache else slow[:1]
    alone = first + [name for name in files if is_functional(name)]
    rest = [name for name in slow if name not in alone] + [name for name in files if name not in alone + slow]
    count = 4 * processes if shared_cache else max(1, processes - 1)
    return [[name] for name in alone] + [group for group in (rest[i::count] for i in range(count)) if group]


def is_functional(name: str) -> bool:
    return name.startswith("tests/functional/")


def files_without_result(files: list[str], evidence: dict[str, dict]) -> list[str]:
    """Return the test files of which no test left a result."""
    seen = {node.split("::")[0] for node in evidence}
    return [name for name in files if name not in seen]


def merge_junit(parts: list[pathlib.Path], target: pathlib.Path) -> None:
    """Write one JUnit report holding the suites of every part."""
    suites = ElementTree.Element("testsuites")
    for part in parts:
        if part.exists():
            suites.extend(ElementTree.parse(part).getroot().iter("testsuite"))
    target.parent.mkdir(parents=True, exist_ok=True)
    ElementTree.ElementTree(suites).write(target, encoding="utf-8", xml_declaration=True)


def run_group(number: int, files: list[str], work: pathlib.Path) -> tuple[int, str]:
    """Run one group; return the exit code of pytest and its output."""
    command = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"]
    command += [f"--req-evidence={work / f'evidence-{number}.json'}", f"--junitxml={work / f'junit-{number}.xml'}"]
    if not is_functional(files[0]):
        command += ["--cov", "--cov-report=", "--cov-fail-under=0"]  # the threshold is applied to the joined data
    environment = {**os.environ, "COVERAGE_FILE": str(work / f".coverage.{number}"), "PYTHONIOENCODING": "utf-8"}
    done = subprocess.run(
        [*command, *files],
        cwd=ROOT,
        env=environment,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    return done.returncode, done.stdout


def report_coverage(work: pathlib.Path) -> bool:
    """Join the coverage of the groups, write coverage.xml and print the table; False under the threshold."""
    coverage = [sys.executable, "-m", "coverage"]
    steps = (["combine", "-q", str(work)], ["xml", "-q"], ["report"])
    return all([subprocess.run([*coverage, *step], cwd=ROOT, check=False).returncode == 0 for step in steps])


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Run the test files in parallel processes and join their results.")
    parser.add_argument("suite", choices=FOLDERS)
    parser.add_argument("--evidence", type=pathlib.Path)
    parser.add_argument("--junit", type=pathlib.Path)
    parser.add_argument("--processes", type=int, default=os.cpu_count() or 1)
    options = parser.parse_args(argv)
    # A Windows console may not have every character of a test output: show a substitute, never stop there.
    sys.stdout.reconfigure(errors="replace")

    started = time.monotonic()
    files = find_files(FOLDERS[options.suite])
    shared_cache = warm_up_parser()
    if not shared_cache:
        print("The cache of the SysML parser cannot be shared: fewer groups.", flush=True)
    groups = make_groups(files, max(1, options.processes), shared_cache)
    evidence: dict[str, dict] = {}
    passed = True
    with tempfile.TemporaryDirectory() as folder:
        work = pathlib.Path(folder)
        with ThreadPoolExecutor(max(1, options.processes)) as pool:
            results = pool.map(lambda item: run_group(item[0], item[1], work), enumerate(groups))
            for group, (code, output) in zip(groups, results, strict=True):
                if code != 0:
                    passed = False
                    print(f"FAILED ({code}): {' '.join(group)}\n{output}")
                else:
                    more = f" and {len(group) - 1} more" if len(group) > 1 else ""
                    print(f"{output.strip().splitlines()[-1]}  {group[0]}{more}", flush=True)
        for number in range(len(groups)):
            part = work / f"evidence-{number}.json"
            if part.exists():
                evidence.update(json.loads(part.read_text(encoding="utf-8")))
        if options.junit:
            merge_junit([work / f"junit-{number}.xml" for number in range(len(groups))], options.junit)
        if options.suite != "functional" and not report_coverage(work):
            passed = False
    if options.evidence:
        options.evidence.parent.mkdir(parents=True, exist_ok=True)
        options.evidence.write_text(json.dumps(evidence, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    missing = files_without_result(files, evidence)
    if missing:
        passed = False
        print(f"No result from: {', '.join(missing)}")
    outcomes = [entry["outcome"] for entry in evidence.values()]
    counts = ", ".join(f"{outcomes.count(name)} {name}" for name in sorted(set(outcomes))) or "no test"
    print(f"{len(evidence)} tests ({counts}) of {len(files)} files in {time.monotonic() - started:.0f} s")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
