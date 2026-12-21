"""Checks of eval/question-reviews.yaml, the review of the questions written after the defense.

The question files stay frozen by their SHA-256, so the review is a separate record: each entry must name the
frozen hash of its file (the one in eval/run.py), every question of that file once, a reviewer and a date.
"""

import datetime
import importlib.util
import pathlib

import yaml

ROOT = pathlib.Path(__file__).resolve().parents[2]
REVIEWS = ROOT / "eval" / "question-reviews.yaml"
spec = importlib.util.spec_from_file_location("eval_run", ROOT / "eval" / "run.py")
run = importlib.util.module_from_spec(spec)
spec.loader.exec_module(run)

FROZEN = {"eval/questions-heldout.yaml": run.HELDOUT_SHA256, "eval/questions-xl.yaml": run.XL_SHA256}


def load():
    return yaml.safe_load(REVIEWS.read_text(encoding="utf-8"))["reviews"]


def test_each_review_names_the_frozen_hash_of_its_file():
    reviews = load()
    assert sorted(r["file"] for r in reviews) == sorted(FROZEN)
    for review in reviews:
        assert review["sha256"] == FROZEN[review["file"]]
        assert run.sha256_lf(ROOT / review["file"]) == review["sha256"]


def test_each_review_covers_every_question_of_its_file_once():
    for review in load():
        questions = yaml.safe_load((ROOT / review["file"]).read_text(encoding="utf-8"))["questions"]
        assert sorted(review["questions"]) == sorted(q["id"] for q in questions)
        assert len(set(review["questions"])) == len(review["questions"])


def test_each_review_has_a_reviewer_a_date_and_an_outcome():
    for review in load():
        assert review["reviewer"] and not review["reviewer"].startswith("pending")
        datetime.date.fromisoformat(review["date"])
        assert review["outcome"].strip()
