"""Generate the large digital threads of version 3: a water treatment plant that does not exist (plan step V3-L).

    python scripts/generate_plant.py            write data/plant-240 and data/plant-1008
    python scripts/generate_plant.py --check    fail when a folder differs from what the script writes

The threads of the case studies written by hand stop at about 60 requirements. This script writes threads of the
same four layers (requirements, SysML v2 model, test cases, results) at any size, to compare the copilot with a
model that reads the text when that text no longer fits in a prompt. Everything is drawn from a fixed seed, so
the reference links are known by construction and the same files are written on every machine.

The plant has areas; an area has a supervisor, a power board and 8 modules; a module has a controller, a sensor
and an actuator, and 6 requirements. No test case was executed: every result is recorded as not run.
"""

import argparse
import json
import random
import sys
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEED = 20261222
SIZES = {"plant-240": 5, "plant-1008": 21}
"""Folder of data/ and number of areas; an area has 48 requirements."""

AREAS = [
    *("Intake", "Screening", "Grit", "Coagulation", "Flocculation", "Clarifier", "SandFilter", "CarbonFilter"),
    *("Ozone", "Membrane", "Softening", "Disinfection", "Remineral", "ClearWell", "HighLift", "Booster"),
    *("Backwash", "SludgeThickening", "SludgeDrying", "WasteWater", "Reservoir"),
]


@dataclass(frozen=True)
class Kind:
    """A kind of module: its names, the quantity it controls and what it does."""

    name: str
    sensor: str
    actuator: str
    quantity: str
    unit: str
    low: int
    high: int
    stop: str
    start: str


KINDS = (
    Kind("Dosing", "Analyser", "DosingPump", "reagent concentration", "mg/L", 2, 40, "stop the dosing pump", "prime"),
    Kind("Level", "LevelProbe", "InletValve", "water level", "cm", 80, 400, "close the inlet valve", "fill"),
    Kind("Flow", "FlowMeter", "ControlValve", "flow rate", "m3/h", 50, 900, "close the control valve", "open"),
    Kind("Pressure", "Manometer", "ReliefValve", "line pressure", "kPa", 120, 800, "open the relief valve", "vent"),
    Kind("Thermal", "Thermometer", "Heater", "water temperature", "degC", 5, 45, "cut the heater", "warm up"),
    Kind("Mixing", "TorqueSensor", "Agitator", "shaft torque", "N.m", 20, 300, "stop the agitator", "ramp up"),
    Kind("Turbidity", "Turbidimeter", "BypassGate", "turbidity", "NTU", 1, 30, "open the bypass gate", "rinse"),
    Kind("Ventilation", "GasDetector", "ExtractFan", "gas concentration", "ppm", 5, 90, "run the extract fan", "purge"),
)


@dataclass
class Thread:
    """The content of one generated digital thread."""

    elements: list[tuple[str, str, str]] = field(default_factory=list)
    """Identifier, name and description of each model element."""
    requirements: list[tuple[str, str, str, str, str]] = field(default_factory=list)
    """Identifier, name, text, type and area of each requirement."""
    tests: list[tuple[str, str, list[str], tuple[str, str, str]]] = field(default_factory=list)
    """Identifier, title, verified requirements and the given, when, then steps of each test case."""
    satisfies: list[tuple[str, str]] = field(default_factory=list)
    depends: list[tuple[str, str]] = field(default_factory=list)

    def element(self, name: str, text: str) -> str:
        identifier = f"PLANT-ME{len(self.elements) + 1:03d}"
        self.elements.append((identifier, name, text))
        return identifier

    @property
    def untested(self) -> list[str]:
        tested = {requirement for _, _, verified, _ in self.tests for requirement in verified}
        return [requirement[0] for requirement in self.requirements if requirement[0] not in tested]


def build(areas: int, seed: int = SEED) -> Thread:
    """Draw a thread of `areas` areas. A smaller thread is the start of a larger one."""
    thread = Thread()
    previous = None
    for index in range(areas):
        # One generator per area: the first areas do not change with the size of the thread.
        previous = _area(thread, AREAS[index], random.Random(f"{seed}/{index}"), previous if index % 3 else None)
    return thread


def _area(thread: Thread, area: str, rng: random.Random, upstream: str | None) -> str:
    """Add an area; return the identifier of its supervisor. Areas are chained by groups of 3."""
    supervisor = thread.element(f"{area}Supervisor", f"Coordinates the modules of the {area} area.")
    power = thread.element(f"{area}PowerBoard", f"Supplies the actuators of the {area} area.")
    if upstream:
        thread.depends.append((supervisor, upstream))
    controllers: list[str] = []
    for kind in rng.sample(KINDS, len(KINDS)):
        name = f"{area}{kind.name}"
        controller = thread.element(f"{name}Controller", f"Controls the {kind.quantity} of the {area} area.")
        sensor = thread.element(f"{name}{kind.sensor}", f"Measures the {kind.quantity} of the {area} area.")
        actuator = thread.element(f"{name}{kind.actuator}", f"Acts on the {kind.quantity} of the {area} area.")
        thread.depends += [(supervisor, controller), (controller, sensor), (actuator, controller)]
        if rng.random() < 0.4:
            thread.depends.append((actuator, power))
        if controllers and rng.random() < 0.4:
            thread.depends.append((controller, rng.choice(controllers)))
        controllers.append(controller)
        _module(thread, area, kind, rng, {"c": controller, "s": sensor, "a": actuator, "v": supervisor, "p": power})
    return supervisor


def _module(thread: Thread, area: str, kind: Kind, rng: random.Random, parts: dict[str, str]) -> None:
    """The 6 requirements of a module, their satisfy links and their test cases."""
    span = kind.high - kind.low
    low = kind.low + rng.randrange(max(1, span // 4))
    high = low + max(1, span // 4) + rng.randrange(max(1, span // 4))
    alarm, trip = high + max(1, span // 10), high + max(2, span // 5)
    seconds = [rng.choice((1, 2, 3, 5, 10, 15, 20, 30, 45, 60)) for _ in range(5)]
    module = f"{area} {kind.name.lower()} module"
    what, unit = kind.quantity, kind.unit
    drafts = [
        ("KeepsRange", "performance", "cs", f"While the {area} area is in service, the {module} shall keep the {what} "
         f"between {low} and {high} {unit}.",
         ("The area is in service.", f"The {what} is disturbed by a step.",
          f"It returns between {low} and {high} {unit}.")),
        ("HighAlarm", "functional", "cs", f"When the {what} exceeds {alarm} {unit}, the {module} shall raise a high "
         f"alarm within {seconds[0]} s.",
         ("The area is in service.", f"The {what} is raised above {alarm} {unit}.",
          f"A high alarm is raised within {seconds[0]} s.")),
        ("TripsOnExcess", "safety", "ca", f"When the {what} exceeds {trip} {unit}, the {module} shall {kind.stop} "
         f"within {seconds[1]} s.",
         ("The high alarm is active.", f"The {what} is raised above {trip} {unit}.",
          f"The module shall {kind.stop} within {seconds[1]} s.")),
        ("HoldsOnSensorFault", "safety", "c", f"When the sensor gives no valid measurement for {seconds[2]} s, the "
         f"{module} shall hold its last command and report a fault.",
         ("The module is regulating.", f"The sensor is disconnected for {seconds[2]} s.",
          "The last command is held and a fault is reported.")),
        ("StartsOnRequest", "functional", "a", f"When the supervisor requests a start, the {module} shall {kind.start} "
         f"within {seconds[3]} s.",
         ("The module is stopped.", "The supervisor requests a start.", f"The start ends within {seconds[3]} s.")),
        ("RecordsValues", "functional", "s", f"The {module} shall record the {what} every {seconds[4]} s.",
         ("The area is in service.", "The record is read after ten minutes.",
          f"It holds one value every {seconds[4]} s.")),
    ]  # fmt: skip
    first = len(thread.requirements)
    for name, type_, letters, text, _ in drafts:
        identifier = f"PLANT-R{len(thread.requirements) + 1:04d}"
        thread.requirements.append((identifier, f"{area}{kind.name}{name}", text, type_, area))
        extra = rng.choice("vp") if rng.random() < 0.15 else ""
        thread.satisfies += [(parts[letter], identifier) for letter in letters + extra]
    for position, (name, _, _, _, steps) in enumerate(drafts):
        for number in range(1, rng.choices((0, 1, 2, 3), weights=(22, 55, 18, 5))[0] + 1):
            verified = [thread.requirements[first + position][0]]
            if rng.random() < 0.08:
                verified.append(thread.requirements[first + (position + 1) % len(drafts)][0])
            title = f"{area} {kind.name} {name}, case {number}"
            thread.tests.append((f"PLANT-T{len(thread.tests) + 1:04d}", title, sorted(verified), steps))


# Files


def requirements_yaml(thread: Thread, name: str) -> str:
    lines = [
        "# Generated by scripts/generate_plant.py: do not edit. The plant does not exist.",
        "schema_version: 1",
        f'case_study: "{name}"',
        "requirements:",
    ]
    untested = set(thread.untested)
    for identifier, title, text, type_, area in thread.requirements:
        lines += [
            f'  - id: "{identifier}"',
            f'    name: "{title}"',
            f'    text: "{text}"',
            f'    type: "{type_}"',
            f'    source: {{document: "generated", section: "{area}", identifiers: ["{identifier}"]}}',
            f"    tested: {'false' if identifier in untested else 'true'}",
        ]
    return "\n".join(lines) + "\n"


def model_sysml(thread: Thread) -> str:
    names = {identifier: name for identifier, name, _ in thread.elements}
    usage = {name: name[0].lower() + name[1:] for name in names.values()}
    titles = {identifier: title for identifier, title, *_ in thread.requirements}
    lines = ["// Generated by scripts/generate_plant.py: do not edit. The plant does not exist.", "package PLANT {", ""]
    for identifier, name, text in thread.elements:
        lines += [f"    part def <'{identifier}'> {name} {{", f"        doc /* {text} */", "    }"]
    lines += ["", "    part def <'PLANT-ME000'> TreatmentPlant {", "        doc /* The whole plant. */"]
    lines += [f"        part {usage[name]} : {name};" for name in names.values()]
    lines += ["    }", "    part plant : TreatmentPlant;", ""]
    for identifier, title in titles.items():
        lines += [
            f"    requirement def <'{identifier}'> {title} {{",
            "        subject plant : TreatmentPlant;",
            "    }",
            f"    requirement r{identifier[7:]} : {title};",
        ]
    lines.append("")
    lines += [f"    satisfy r{r[7:]} by plant.{usage[names[part]]};" for part, r in thread.satisfies]
    lines.append("")
    lines += [f"    dependency from {names[a]} to {names[b]};" for a, b in thread.depends]
    return "\n".join([*lines, "}"]) + "\n"


def test_cases_yaml(thread: Thread, name: str) -> str:
    lines = [
        "# Generated by scripts/generate_plant.py: do not edit. The plant does not exist.",
        "schema_version: 1",
        f'case_study: "{name}"',
        f"untested_on_purpose: {json.dumps(thread.untested)}",
        "test_cases:",
    ]
    for identifier, title, verified, (given, when, then) in thread.tests:
        lines += [
            f'  - id: "{identifier}"',
            f'    title: "{title}"',
            f"    verifies: {json.dumps(verified)}",
            f'    given: "{given}"',
            f'    when: "{when}"',
            f'    then: "{then}"',
        ]
    return "\n".join(lines) + "\n"


def results_xml(thread: Thread, name: str) -> str:
    count = len(thread.tests)
    totals = f'tests="{count}" failures="0" errors="0" skipped="{count}"'
    lines = [
        '<?xml version="1.0" encoding="utf-8"?>',
        "<!-- Generated by scripts/generate_plant.py. No test case was executed: the plant does not exist. -->",
        f'<testsuites name="{name}" {totals}>',
        f'  <testsuite name="{name}" {totals}>',
    ]
    for identifier, *_ in thread.tests:
        lines += [
            f'    <testcase classname="{name}" name="{identifier}" time="0">',
            '      <skipped message="not run: generated case study"/>',
            "    </testcase>",
        ]
    return "\n".join([*lines, "  </testsuite>", "</testsuites>"]) + "\n"


def gold_links_csv(thread: Thread) -> str:
    links = [(a, "satisfies", b) for a, b in thread.satisfies]
    links += [(test, "verifies", r) for test, _, verified, _ in thread.tests for r in verified]
    links += [(a, "depends-on", b) for a, b in thread.depends]
    rows = [f"{a},{relation},{b},script,none" for a, relation, b in links]
    return "\n".join(["source_id,relation,target_id,author,reviewer", *rows]) + "\n"


def _object(properties: dict, **more) -> dict:
    return {
        "type": "object",
        "additionalProperties": False,
        "required": list(properties),
        "properties": properties,
        **more,
    }


def _schema(title: str, name: str, items: dict) -> str:
    properties = {"schema_version": {"const": 1}, "case_study": {"const": name}, **items}
    content = {"$schema": "http://json-schema.org/draft-07/schema#", "title": title, **_object(properties)}
    return json.dumps(content, indent=2) + "\n"


def schemas(name: str) -> tuple[str, str]:
    """JSON Schemas of the requirements and of the test cases."""
    text = {"type": "string", "minLength": 1}
    requirement = {"type": "string", "pattern": "^PLANT-R[0-9]{4}$"}
    several = {"type": "array", "minItems": 1, "uniqueItems": True, "items": requirement}
    item = {
        "id": requirement,
        "name": {"type": "string", "pattern": "^[A-Z][A-Za-z0-9]+$"},
        "text": text,
        "type": {"enum": ["functional", "performance", "safety"]},
        "source": _object({"document": {"const": "generated"}, "section": {"enum": AREAS}, "identifiers": several}),
        "tested": {"type": "boolean"},
    }
    test = {
        "id": {"type": "string", "pattern": "^PLANT-T[0-9]{4}$"},
        "title": text,
        "verifies": several,
        **dict.fromkeys(("given", "when", "then"), text),
    }
    return (
        _schema(f"{name} requirements", name, {"requirements": {"type": "array", "items": _object(item)}}),
        _schema(
            f"{name} test cases",
            name,
            {"untested_on_purpose": several, "test_cases": {"type": "array", "items": _object(test)}},
        ),
    )


def files(name: str, areas: int) -> dict[str, str]:
    """Content of every generated file of a folder, by relative path."""
    thread = build(areas)
    requirements_schema, tests_schema = schemas(name)
    return {
        "requirements.yaml": requirements_yaml(thread, name),
        "requirements.schema.json": requirements_schema,
        "model/plant.sysml": model_sysml(thread),
        "tests/test-cases.yaml": test_cases_yaml(thread, name),
        "tests/test-cases.schema.json": tests_schema,
        "tests/results/results-not-run.xml": results_xml(thread, name),
        "gold-links.csv": gold_links_csv(thread),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="write nothing; fail when a file differs")
    check = parser.parse_args(argv).check
    different = []
    for name, areas in SIZES.items():
        for relative, content in files(name, areas).items():
            path = ROOT / "data" / name / relative
            if check:
                if not path.exists() or path.read_text(encoding="utf-8") != content:
                    different.append(path.relative_to(ROOT).as_posix())
                continue
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8", newline="\n")
    if different:
        print("different from the script: " + ", ".join(different), file=sys.stderr)
    return 1 if different else 0


if __name__ == "__main__":
    raise SystemExit(main())
