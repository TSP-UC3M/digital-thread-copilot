"""Check the reference links of the case study (plan step D5) against D2, D3 and D4.

Each identifier of data/gpca/gold-links.csv exists, the links are exactly those of the model and of the
test cases, and each row has a reviewer who is not its author.

Usage:
    python scripts/check_gold_links.py                          check data/gpca
    python scripts/check_gold_links.py --folder data/gpca-xl    check another case study folder (plan B2)
"""

import argparse
import csv
import pathlib
import re
import sys

import yaml

ROOT = pathlib.Path(__file__).resolve().parents[1]
GPCA = ROOT / "data" / "gpca"
COLUMNS = ["source_id", "relation", "target_id", "author", "reviewer"]


def expected_links(folder: pathlib.Path = GPCA) -> tuple[set[str], set[tuple[str, str, str]]]:
    """Return the identifiers of D2 to D4 and the links of the model and of the test cases."""
    (model_file,) = (folder / "model").glob("*.sysml")  # one model per case study
    model = model_file.read_text(encoding="utf-8")
    suite = yaml.safe_load((folder / "tests" / "test-cases.yaml").read_text(encoding="utf-8"))["test_cases"]
    requirements = yaml.safe_load((folder / "requirements.yaml").read_text(encoding="utf-8"))["requirements"]
    definition = r"^\s*(?:part|port|requirement) def <'([^']+)'> (\w+)"
    short = {name: ident for ident, name in re.findall(definition, model, re.M)}
    usage = {name: short[kind] for name, kind in re.findall(r"^\s*(?:part|requirement) (\w+) : (\w+);", model, re.M)}
    ids = {r["id"] for r in requirements} | {t["id"] for t in suite} | {i for i in short.values() if "-ME" in i}
    names = short | usage
    satisfy = re.findall(r"^\s*satisfy (\w+) by (?:\w+\.)*(\w+);", model, re.M)
    depend = re.findall(r"^\s*dependency from (\w+) to (\w+);", model, re.M)
    links = {(usage[part], "satisfies", usage[req]) for req, part in satisfy}
    links |= {(names[a], "depends-on", names[b]) for a, b in depend}
    links |= {(t["id"], "verifies", r) for t in suite for r in t["verifies"]}
    return ids, links


def problems(rows: list[dict[str, str]], ids: set[str], links: set[tuple[str, str, str]]) -> list[str]:
    """Return one message per defect of the rows."""
    found = []
    keys = [(r["source_id"], r["relation"], r["target_id"]) for r in rows]
    for key, row in zip(keys, rows, strict=True):
        label = " ".join(key)
        found += [f"{label}: unknown identifier {i}" for i in (key[0], key[2]) if i not in ids]
        if not re.fullmatch(r"[A-Z]{2}", row["reviewer"]) or row["reviewer"] == row["author"]:
            found.append(f"{label}: no reviewer other than the author")
    found += [f"{' '.join(k)}: duplicate row" for k in sorted(set(keys)) if keys.count(k) > 1]
    found += [f"{' '.join(k)}: not in the model or the test cases" for k in sorted(set(keys) - links)]
    found += [f"{' '.join(k)}: missing row" for k in sorted(links - set(keys))]
    return found


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--folder", type=pathlib.Path, default=GPCA, help="case study folder, relative to the repository root"
    )
    folder = ROOT / parser.parse_args([] if argv is None else argv).folder
    with (folder / "gold-links.csv").open(encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames != COLUMNS:
            print(f"unexpected columns: {reader.fieldnames}")
            return 1
        rows = list(reader)
    found = problems(rows, *expected_links(folder))
    print("\n".join([*found, f"{len(rows)} rows, {len(found)} problems"]))
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
