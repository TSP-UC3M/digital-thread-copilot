"""Tests of scripts/run_tests.py: no test file is left out, and a failure stops the run."""

import importlib.util
import os
import pathlib
import subprocess
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "run_tests.py"
spec = importlib.util.spec_from_file_location("run_tests", SCRIPT)
run_tests = importlib.util.module_from_spec(spec)
spec.loader.exec_module(run_tests)


@pytest.mark.parametrize("shared_cache", [True, False])
@pytest.mark.parametrize("processes", [1, 2, 4, 7])
def test_every_file_is_in_exactly_one_group_and_the_two_suites_are_never_mixed(processes, shared_cache):
    files = run_tests.find_files(run_tests.FOLDERS["all"])
    groups = run_tests.make_groups(files, processes, shared_cache)
    assert sorted(name for group in groups for name in group) == files
    assert all(len({run_tests.is_functional(name) for name in group}) == 1 for group in groups)


def test_the_files_are_those_that_pytest_collects():
    on_disk = {path.relative_to(ROOT).as_posix() for path in (ROOT / "tests").rglob("*.py")}
    tests = {name for name in on_disk if "def test_" in (ROOT / name).read_text(encoding="utf-8")}
    assert tests <= set(run_tests.find_files(run_tests.FOLDERS["all"]))


def test_a_file_without_a_result_is_reported():
    evidence = {"tests/unit/test_a.py::test_one[x]": {"outcome": "passed"}}
    assert run_tests.files_without_result(["tests/unit/test_a.py", "tests/unit/test_b.py"], evidence) == [
        "tests/unit/test_b.py"
    ]


def test_a_failing_test_and_a_file_without_a_test_fail_the_run(tmp_path):
    scripts, unit, functional = tmp_path / "scripts", tmp_path / "tests" / "unit", tmp_path / "tests" / "functional"
    for folder in (scripts, unit, functional):
        folder.mkdir(parents=True)
    (scripts / "run_tests.py").write_text(SCRIPT.read_text(encoding="utf-8"), encoding="utf-8")
    conftest = (ROOT / "tests" / "conftest.py").read_text(encoding="utf-8")
    (tmp_path / "tests" / "conftest.py").write_text(conftest, encoding="utf-8")

    def run():
        command = [sys.executable, str(scripts / "run_tests.py"), "functional", "--processes", "1"]
        console = {**os.environ, "PYTHONIOENCODING": "cp1252"}  # as on Windows: no arrow in this encoding
        return subprocess.run(command, capture_output=True, text=True, encoding="cp1252", env=console, check=False)

    (functional / "test_good.py").write_text("def test_good():\n    assert True\n", encoding="utf-8")
    good = run()
    assert good.returncode == 0, good.stdout + good.stderr
    assert "1 tests (1 passed) of 1 files" in good.stdout

    bad = functional / "test_bad.py"
    bad.write_text("def test_bad():\n    assert False, 'a \u2192 b'\n", encoding="utf-8")
    failed = run()
    assert failed.returncode == 1 and "a ? b" in failed.stdout

    bad.write_text("", encoding="utf-8")
    empty = run()
    assert empty.returncode == 1 and "No result from: tests/functional/test_bad.py" in empty.stdout


@pytest.mark.parametrize("code", [0, 1])
def test_the_parser_reads_the_small_models_once_and_its_cache_is_checked(monkeypatch, code):
    commands = []

    def run(command, **options):
        commands.append(command)
        return subprocess.CompletedProcess(command, code)

    monkeypatch.setattr(run_tests.subprocess, "run", run)
    assert run_tests.warm_up_parser() is (code == 0)
    models = [pathlib.Path(name).relative_to(ROOT).as_posix() for name in commands[0][3:]]
    assert "data/gpca/model/gpca.sysml" in models
    assert "data/plant-1008/model/plant.sysml" not in models, "too long to parse for a warm-up"


def test_without_a_shared_cache_there_is_one_group_per_process():
    files = run_tests.find_files(run_tests.FOLDERS["unit"])
    assert len(run_tests.make_groups(files, 4, shared_cache=False)) == 4
