"""Run the 12 test cases of the GPCA case study on the executable reference model (decision T7-A).

Usage:
    python scripts/gpca_run_tests.py          write data/gpca/tests/results/results-computed.xml
    python scripts/gpca_run_tests.py --check  exit 1 if the committed file differs from a new run
    python scripts/gpca_run_tests.py --folder data/gpca-xl [--check]
                                              same on another case study folder (plan B2)

The results are computed by `data/gpca/reference_model/runner.py`, never written by hand; the file has no date,
so a new run on the same commit gives the same file. Prints one line per test case and the counts.
"""

import argparse
import importlib.util
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
GPCA = ROOT / "data" / "gpca"
TEST_CASES = GPCA / "tests" / "test-cases.yaml"
RESULTS = GPCA / "tests" / "results" / "results-computed.xml"


def load_runner(gpca: Path = GPCA):
    spec = importlib.util.spec_from_file_location("gpca_reference_model_runner", gpca / "reference_model" / "runner.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def run(gpca: Path = GPCA) -> tuple[str, dict[str, tuple[str, str]]]:
    """JUnit XML of a new run on the case study folder `gpca` and the result of each test case."""
    runner = load_runner(gpca)
    test_cases_file = TEST_CASES if gpca == GPCA else gpca / "tests" / "test-cases.yaml"
    test_cases = yaml.safe_load(test_cases_file.read_text(encoding="utf-8"))["test_cases"]
    results = runner.execute([case["id"] for case in test_cases])
    return runner.junit(test_cases, results), results


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="compare a new run with the committed file")
    parser.add_argument("--folder", type=Path, help="case study folder, relative to the repository root")
    arguments = parser.parse_args(argv)
    gpca = GPCA if arguments.folder is None else ROOT / arguments.folder
    results_file = RESULTS if arguments.folder is None else gpca / "tests" / "results" / "results-computed.xml"
    text, results = run(gpca)
    for test_case, (status, reason) in results.items():
        print(f"{test_case}: {status}" + (f" ({reason})" if reason else ""))
    statuses = [status for status, _ in results.values()]
    print(
        f"{len(statuses)} test cases: {statuses.count('passed')} passed, {statuses.count('failed')} failed, "
        f"{statuses.count('not-run')} not run"
    )
    relative = results_file.relative_to(ROOT).as_posix()
    if arguments.check:
        if not results_file.exists() or results_file.read_text(encoding="utf-8") != text:
            print(f"{relative} is not up to date: run python scripts/gpca_run_tests.py")
            return 1
        print(f"{relative} is up to date")
        return 0
    results_file.write_text(text, encoding="utf-8", newline="\n")
    print(f"written {relative}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
