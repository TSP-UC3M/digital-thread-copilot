"""Single entry command of the development tasks. Works on Windows and Linux.

    python scripts/dev.py all          install, then lint and all tests (fresh clone)
    python scripts/dev.py install      install the pinned tools and the package
    python scripts/dev.py lint         static checks, formatting check and import contracts
    python scripts/dev.py unit         unit tests with the coverage threshold
    python scripts/dev.py functional   functional tests
    python scripts/dev.py quality      unit tests, then docs/quality.md
    python scripts/dev.py vcrm         all tests with evidence, then reports/vcrm.md
    python scripts/dev.py check        lint, unit and functional tests

The tests run in parallel processes, see scripts/run_tests.py.

Run it from the repository root, inside the virtual environment.
"""

import subprocess
import sys

PYTHON = [sys.executable, "-m"]

TASKS = {
    "install": [
        [*PYTHON, "pip", "install", "-r", "requirements-dev.txt"],
        [*PYTHON, "pip", "install", "--no-deps", "-e", "."],
    ],
    "lint": [
        [*PYTHON, "ruff", "check", "src", "tests", "scripts"],
        [
            *PYTHON,
            "ruff",
            "format",
            "--check",
            "src",
            "tests",
            "scripts/dev.py",
            "scripts/run_tests.py",
            "scripts/quality_report.py",
        ],
        # import-linter has no `python -m` entry point: its console script is called through Python.
        [sys.executable, "-c", "from importlinter.cli import lint_imports_command; lint_imports_command()"],
    ],
    "unit": [
        [sys.executable, "scripts/run_tests.py", "unit"],
    ],
    "functional": [
        [sys.executable, "scripts/run_tests.py", "functional"],
    ],
}
TASKS["check"] = [*TASKS["lint"], *TASKS["unit"], *TASKS["functional"]]
TASKS["all"] = [*TASKS["install"], *TASKS["check"]]
TASKS["quality"] = [*TASKS["unit"], [sys.executable, "scripts/quality_report.py"]]
TASKS["vcrm"] = [
    [sys.executable, "scripts/run_tests.py", "all", "--evidence", "reports/evidence.json"],
    [sys.executable, "scripts/vcrm.py"],
]


def main(argv: list[str]) -> int:
    if len(argv) != 1 or argv[0] not in TASKS:
        print(__doc__)
        return 2
    for command in TASKS[argv[0]]:
        print("+ " + " ".join(command[1:]), flush=True)
        code = subprocess.run(command, check=False).returncode
        if code != 0:
            print(f"FAILED ({code}): {' '.join(command[1:])}")
            return code
    print(f"OK: {argv[0]}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
