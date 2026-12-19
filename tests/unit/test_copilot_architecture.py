"""Unit tests of the architecture proposal (plan step H5, FR-GEN-02, FR-GRD-02; decision H5-T; flat input X13).

The tool `propose_architecture` of `core.tools` checks one part per call (flat string input); `assemble` joins
the parts into one SysML v2 snippet and validates it; the command `AddArchitecture` of `copilot.proposals`
adds it to the model after confirmation. Every write goes to a copy of
the case study in a temporary folder, never to data/.
"""

import shutil
from pathlib import Path

import jsonschema
import pytest

from digital_thread_copilot.__main__ import case_study_repository
from digital_thread_copilot.copilot.commands import Commands
from digital_thread_copilot.copilot.proposals import AddArchitecture, ProposalError, propose_architecture
from digital_thread_copilot.core.tools import TOOLS, ToolError, call, generation_tools
from digital_thread_copilot.core.tools.propose_architecture import (
    ASSEMBLED_SCHEMA,
    assemble,
    insert,
    next_element_ids,
    parse,
    split_requirements,
    usage_name,
)

ROOT = Path(__file__).resolve().parents[2]
MODEL = (ROOT / "data" / "gpca" / "model" / "gpca.sysml").read_text(encoding="utf-8")
REQUIREMENTS = ["GPCA-R01", "GPCA-R02", "GPCA-R03"]
PARTS = [
    {
        "name": "DeliveryInterlock",
        "doc": "Stops the pump mechanism unless the pump is in therapy.",
        "satisfies": ["GPCA-R01", "GPCA-R02"],
    },
    {"name": "BasalFlowRegulator", "doc": "Keeps the basal flow rate within its tolerance.", "satisfies": ["GPCA-R03"]},
]


@pytest.fixture(scope="module")
def repository():
    return case_study_repository(ROOT)


@pytest.fixture
def root(tmp_path) -> Path:
    for folder in ("data/gpca", "shapes", "ontology"):
        shutil.copytree(ROOT / folder, tmp_path / folder)
    return tmp_path


def flat(part) -> dict:
    """The arguments of one call of the tool for a part given as name, doc and satisfies."""
    return {"name": part["name"], "description": part["doc"], "requirements": ", ".join(part["satisfies"])}


def propose(repository, arguments, model=MODEL) -> dict:
    return call(repository, "propose_architecture", arguments, generation_tools({}, model))


def accepted(repository, parts=PARTS) -> list[dict]:
    return [propose(repository, flat(part))["part"] for part in parts]


def satisfied_by(repository, requirement: str) -> set[str]:
    links = call(repository, "trace", {"id": requirement})["links"]
    return {link["id"] for link in links if link["relation"] == "satisfies" and link["direction"] == "incoming"}


@pytest.mark.req("FR-GEN-02")
def test_one_call_checks_one_part_with_flat_string_arguments(repository):
    result = propose(
        repository,
        {"name": "DeliveryInterlock", "description": "Stops the pump.", "requirements": " GPCA-R01 ,GPCA-R02"},
    )

    assert result == {
        "proposed": True,
        "part": {
            "name": "DeliveryInterlock",
            "usage": "deliveryInterlock",
            "doc": "Stops the pump.",
            "satisfies": ["GPCA-R01", "GPCA-R02"],
        },
        "errors": [],
    }
    properties = generation_tools({}, MODEL)["propose_architecture"].input_schema["properties"]
    assert {spec["type"] for spec in properties.values()} == {"string"}, "flat input: strings only"
    assert "GPCA-ME" not in str(result), "the identifiers of the new parts are given by the assembly"


def test_the_requirements_are_split_on_commas_each_once():
    assert split_requirements("GPCA-R01, GPCA-R02,GPCA-R01") == ["GPCA-R01", "GPCA-R02"]


@pytest.mark.req("FR-GEN-02")
@pytest.mark.parametrize(
    ("arguments", "error"),
    [
        ({**flat(PARTS[0]), "name": "ModeController"}, "the name ModeController is already used"),
        ({**flat(PARTS[0]), "description": "Ends a comment */ too early."}, "must not contain"),
    ],
)
def test_an_invalid_part_is_not_proposed_and_says_why(repository, arguments, error):
    result = propose(repository, arguments)

    assert result["proposed"] is False
    assert any(error in message for message in result["errors"]), result["errors"]


@pytest.mark.req("FR-GEN-02")
def test_a_snippet_for_three_requirements_parses_with_zero_error(repository):
    result = assemble(accepted(repository), MODEL, REQUIREMENTS)
    jsonschema.validate(result, ASSEMBLED_SCHEMA)

    assert result["proposed"] is True and result["errors"] == []
    assert [part["id"] for part in result["parts"]] == ["GPCA-ME19", "GPCA-ME20"]
    parse(insert(MODEL, result["snippet"]))  # raises on a syntax error
    for requirement, usage in (
        ("r01", "deliveryInterlock"),
        ("r02", "deliveryInterlock"),
        ("r03", "basalFlowRegulator"),
    ):
        assert f"satisfy {requirement} by {usage};" in result["snippet"]


def test_the_next_identifier_is_the_highest_of_the_model_plus_one():
    assert next_element_ids(MODEL, 2) == ["GPCA-ME19", "GPCA-ME20"]  # GPCA-ME15 to ME18 are ports
    assert next_element_ids(MODEL.replace("GPCA-ME18", "GPCA-ME41"), 1) == ["GPCA-ME42"]
    with pytest.raises(ToolError):
        next_element_ids("package Empty { }", 1)


def test_without_requirements_the_assembly_takes_those_of_the_parts(repository):
    result = assemble(accepted(repository, [PARTS[1], PARTS[0]]), MODEL)

    assert result["proposed"] is True and result["requirements"] == ["GPCA-R03", "GPCA-R01", "GPCA-R02"]
    assert [part["id"] for part in result["parts"]] == ["GPCA-ME19", "GPCA-ME20"]


@pytest.mark.req("FR-GEN-02")
@pytest.mark.parametrize(
    ("requirements", "parts", "error"),
    [
        (["GPCA-R01", "GPCA-R04"], PARTS[:1], "GPCA-R04: no proposed part satisfies it"),
        (["GPCA-R01"], PARTS[:1], "satisfies GPCA-R02, which is not one of the requirements"),
        (REQUIREMENTS, [{**PARTS[0], "name": "ModeController"}, PARTS[1]], "the name ModeController is already used"),
        (REQUIREMENTS, [PARTS[0], {**PARTS[1], "name": "DeliveryInterlock"}], "is proposed twice"),
        (REQUIREMENTS, [{**PARTS[0], "doc": "Ends a comment */ too early."}, PARTS[1]], "must not contain"),
    ],
)
def test_an_invalid_proposal_is_not_proposed_and_says_why(requirements, parts, error):
    result = assemble(parts, MODEL, requirements)

    assert result["proposed"] is False and result["snippet"] == ""
    assert any(error in message for message in result["errors"]), result["errors"]


def test_an_identifier_that_is_not_a_requirement_is_refused(repository):
    with pytest.raises(ToolError, match="GPCA-ME02 is a model_element"):
        propose(repository, {**flat(PARTS[0]), "requirements": "GPCA-ME02"})
    for wrong in ({"name": "lowerCase"}, {"requirements": "GPCA-R01 and GPCA-R02"}, {"requirements": ["GPCA-R01"]}):
        with pytest.raises(ToolError, match="invalid arguments"):
            propose(repository, {**flat(PARTS[0]), **wrong})


def test_the_tool_is_not_a_default_tool_of_the_agent():
    assert "propose_architecture" not in TOOLS and "traceability_report" not in TOOLS
    assert "propose_architecture" not in generation_tools({})  # bound to a model only when one is given
    assert usage_name("DeliveryInterlock") == "deliveryInterlock"


@pytest.mark.req("FR-GEN-02")
@pytest.mark.req("FR-GRD-02")
def test_a_confirmed_architecture_is_written_and_appears_in_the_graph_after_re_ingestion(root):
    model_file = root / "data" / "gpca" / "model" / "gpca.sysml"
    before = model_file.read_bytes()
    command = propose_architecture(case_study_repository(root), REQUIREMENTS, PARTS, model_file)
    assert isinstance(command, AddArchitecture)
    assert command.artifact == "GPCA-ME19, GPCA-ME20"
    assert command.describe().startswith("Add the part definitions GPCA-ME19, GPCA-ME20 satisfying GPCA-R01")

    assert Commands(confirm=lambda proposed: False).run(command) is False
    assert model_file.read_bytes() == before, "nothing is written without confirmation"

    commands = Commands(confirm=lambda proposed: True)
    assert commands.run(command) is True
    assert [(entry.action, entry.artifact) for entry in commands.log] == [("add architecture", "GPCA-ME19, GPCA-ME20")]
    after = case_study_repository(root)
    assert satisfied_by(after, "GPCA-R01") >= {"GPCA-ME19"} and satisfied_by(after, "GPCA-R02") >= {"GPCA-ME19"}
    assert satisfied_by(after, "GPCA-R03") >= {"GPCA-ME20"}
    assert satisfied_by(after, "GPCA-R01") - {"GPCA-ME19"} == satisfied_by(case_study_repository(ROOT), "GPCA-R01")

    with pytest.raises(ToolError, match="already in gpca.sysml"):
        command.execute()  # the same proposal twice: propose again


def test_an_invalid_architecture_raises_a_proposal_error(root):
    model_file = root / "data" / "gpca" / "model" / "gpca.sysml"
    with pytest.raises(ProposalError, match="GPCA-R03: no proposed part satisfies it"):
        propose_architecture(case_study_repository(root), REQUIREMENTS, PARTS[:1], model_file)


def test_the_line_endings_of_the_model_are_kept(root):
    model_file = root / "data" / "gpca" / "model" / "gpca.sysml"
    model_file.write_bytes(model_file.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))
    command = propose_architecture(case_study_repository(root), REQUIREMENTS, PARTS, model_file)
    Commands(confirm=lambda proposed: True).run(command)
    written = model_file.read_bytes()
    assert b"GPCA-ME20" in written and b"\n" not in written.replace(b"\r\n", b"")
