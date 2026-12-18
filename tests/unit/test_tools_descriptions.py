"""Unit tests of the tool descriptions of version 2 (plan step A1).

Each default tool of v1.0.0 says in its description when the agent should call it several times, for example
`trace` once per requirement to compare counts or `impact` once per changed element. The descriptions of v1.0.0
stay the start of each new description, so the meaning of each tool is unchanged; for `test_results` the
coverage-first wording stays the first sentence (decision T7-DESC). Step A3 adds `coverage_matrix` to the
default tools and points `coverage_gaps` to it for counts. Step X1 ends the description of `impact` with one
sentence on its `kinds` input (tested in tests/unit/test_tools_impact_kinds.py).
"""

import pytest

from digital_thread_copilot.core.tools import TOOLS

# Descriptions of v1.0.0: each new description starts with them.
V1 = {
    "search": (
        "Find the artifacts (by default the requirements) whose identifier, title or text match a text query. "
        "Returns identifiers, titles and texts, best match first."
    ),
    "trace": (
        "Return an artifact (requirement, model element, test case or test result) with its text, and every "
        "artifact directly linked to it: satisfies, verifies, depends-on and reports-on, outgoing and incoming."
    ),
    "impact": (
        "Return the model elements, requirements and test cases affected, directly or indirectly, when a model "
        "element or a requirement changes (transitive depends-on, then satisfies, then verifies)."
    ),
    "test_results": (
        "Return the result of each test case linked to an artifact (the test case itself, or the test cases that "
        "verify a requirement or the requirements of a model element). The linked test cases are run at each "
        "call: passed, failed, or not-run when one cannot be executed."
    ),
    "coverage_gaps": (
        "Return each requirement that no test case verifies; with satisfied_by, only the requirements satisfied "
        "by that model element."
    ),
}

# Sentences added in version 2: when to call the tool several times.
SEVERAL_CALLS = {
    "search": (
        "One call searches one query in one kind: to find several artifacts, or artifacts of several kinds, "
        "call it once per query or once per kind (for example kind model_element after kind requirement), then "
        "pass the identifiers found to the other tools."
    ),
    "trace": (
        "One call traces one artifact: for a question about several artifacts, call it once per artifact. For "
        "example, to compare how many test cases verify each requirement, call it once per requirement, count "
        "the incoming verifies links of each answer, then compare the counts."
    ),
    "impact": (
        "One call takes one changed element: when several model elements or requirements change, call it once "
        "per changed element, then combine the answers, keeping which change affects which artifact."
    ),
    "test_results": (
        "For results over several artifacts, call it once per test case, requirement or model element, then "
        "combine the answers, counting each test case once even when it verifies several requirements."
    ),
    "coverage_gaps": (
        "Without satisfied_by, one call answers for all requirements. To compare model elements, call it once "
        "per model element with satisfied_by. It lists only the requirements with no test case: to count the "
        "test cases of each requirement, call coverage_matrix once."
    ),
}


# Text added after the several-calls sentence by later steps of version 2.
AFTER = {
    "impact": (
        "Ask only for the kinds of artifact the question names with kinds, for example kinds "
        '["model_element"] when the question asks which model elements are affected; without kinds, all three '
        "lists are returned."
    ),
}


def test_the_five_tools_of_v1_come_first_then_the_coverage_matrix_then_the_round_2_tools():
    assert list(V1) == list(SEVERAL_CALLS)
    assert list(TOOLS) == [*V1, "coverage_matrix", "list_artifacts", "query_graph"]


@pytest.mark.parametrize("name", list(V1))
def test_each_description_keeps_v1_then_says_when_to_call_it_several_times(name):
    description = TOOLS[name].description
    assert description == " ".join(part for part in (V1[name], SEVERAL_CALLS[name], AFTER.get(name)) if part)
    assert "once per" in SEVERAL_CALLS[name]


def test_test_results_still_starts_with_coverage_then_execution():
    """T7-DESC: the coverage-first sentence comes first, the execution sentence second, the new text after."""
    description = TOOLS["test_results"].description
    assert description.startswith("Return the result of each test case linked to an artifact (")
    execution = description.index("The linked test cases are run at each call")
    assert description.index("For results over several artifacts") > execution
    assert not description.startswith("Run")


@pytest.mark.parametrize(
    ("name", "example"),
    [
        ("trace", "call it once per requirement"),
        ("impact", "call it once per changed element"),
        ("coverage_gaps", "call coverage_matrix once"),
    ],
)
def test_the_aggregate_examples_name_the_call_to_repeat(name, example):
    assert example in TOOLS[name].description


def test_descriptions_name_only_existing_tools():
    assert "coverage_matrix" in TOOLS
    for name, tool in TOOLS.items():
        for other in ("draft_test_case", "propose_architecture", "traceability_report"):
            assert other not in tool.description, (name, other)
