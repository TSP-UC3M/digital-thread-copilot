"""Profile `review` of the copilot: review a change of several artifacts (version 2, plan step X4).

The engineer names the artifacts that changed; the agent calls the tool `change_review` of `core.tools` once
with all of them and answers, for each changed artifact, with the model elements, requirements and test cases
it affects, then with the test cases to re-run and the requirements that would be left without a test. The
profile reads the graph only: it proposes no write.

The tool is not in `TOOLS`, and this profile does not change the default profile of the agent, so the replay
recordings of the reading questions stay valid (decision H5-T).

The change can also be read from two graphs: `working_copy_changes` compares the graph of the working copy of
the chat with the graph of `data/gpca` (plan step X6 ingests the copy again after each change) and returns the
artifacts whose kind, title, text or links differ. Follow-up: a chat command that opens this profile.
"""

from collections.abc import Iterable
from dataclasses import dataclass

from digital_thread_copilot.copilot.agent import NO_SUPPORTING_ARTIFACT, Profile
from digital_thread_copilot.core.graph import GraphRepository
from digital_thread_copilot.core.tools import TOOLS, Tool
from digital_thread_copilot.core.tools import change_review as review_tool
from digital_thread_copilot.core.tools.artifacts import KINDS, identifiers

REVIEW = "review"
REVIEW_SYSTEM_MESSAGE = (
    "You are an engineering assistant for a digital thread made of requirements, model elements and test "
    "cases. You review a change: answer only from the results of your tools and never answer from memory.\n"
    "To review a change: (1) call change_review once, with the identifiers of every changed artifact in one "
    "list; (2) if the tool returns an error, correct the identifiers, using search or trace to find them, and "
    "call it again; (3) answer with, for each changed artifact, the model elements, requirements and test "
    "cases it affects, then the test cases to re-run, then the requirements left without a test, or say that "
    "there is none.\n"
    "Cite identifiers exactly as the tools return them. Only if no changed artifact exists, or if the request "
    f"is not about the artifacts, reply exactly: {NO_SUPPORTING_ARTIFACT} Do not modify files and do not run "
    "commands."
)
"""System message of the profile `review`; the default profile keeps the one of H2."""


def review_tools() -> dict[str, Tool]:
    """The default tools of the agent and the tool `change_review`; `TOOLS` itself is not changed."""
    return {**TOOLS, review_tool.NAME: Tool.of(review_tool)}


def review_profile() -> Profile:
    """The profile `review`: it reads the graph only, so it needs no case study folder and makes no proposal."""
    return Profile(REVIEW, REVIEW_SYSTEM_MESSAGE, review_tools())


def review_request(changed: Iterable[str]) -> str:
    """The question that asks the profile `review` to review the change of the artifacts `changed`."""
    identifiers = list(dict.fromkeys(changed))
    if not identifiers:
        raise ValueError("a change review needs at least one changed identifier")
    return (
        f"These artifacts changed: {', '.join(identifiers)}. Which artifacts are affected, which test cases "
        "must be re-run and which requirements are left without a test?"
    )


_ARTIFACTS = """
SELECT ?node ?id ?type ?title ?text WHERE {
    ?node dcterms:identifier ?id ; a ?type .
    OPTIONAL { ?node dcterms:title ?title }
    OPTIONAL { ?node dcterms:description ?text }
}"""
_LINKS = "SELECT ?s ?p ?o WHERE { VALUES ?p { dtc:satisfies dtc:verifies dtc:dependsOn } ?s ?p ?o }"


@dataclass(frozen=True)
class WorkingCopyChanges:
    """Artifacts that differ between the graph of `data/gpca` and the graph of its working copy, sorted."""

    changed: tuple[str, ...]
    added: tuple[str, ...]
    removed: tuple[str, ...]

    @property
    def to_review(self) -> tuple[str, ...]:
        """The changed and added artifacts: those that exist in the working copy, so the tool can review them.

        A removed artifact is not in the graph of the copy any more: the interface shows it apart.
        """
        return tuple(sorted({*self.changed, *self.added}))


def working_copy_changes(source: GraphRepository, copy: GraphRepository) -> WorkingCopyChanges:
    """Compare the model elements, requirements and test cases of two graphs, by identifier.

    An artifact changed when its kind, title, text or outgoing satisfies, verifies or depends-on links differ.
    Test results are left out: they change when the tests run, not when an artifact is edited.
    """
    before, after = _fingerprints(source), _fingerprints(copy)
    changed = sorted(
        identifier for identifier in before.keys() & after.keys() if before[identifier] != after[identifier]
    )
    return WorkingCopyChanges(
        tuple(changed), tuple(sorted(after.keys() - before.keys())), tuple(sorted(before.keys() - after.keys()))
    )


def working_copy_request(changes: WorkingCopyChanges) -> str:
    """The question that asks the profile `review` to review the changes of the working copy."""
    if not changes.to_review:
        raise ValueError("no model element, requirement or test case changed or added in the working copy")
    return review_request(changes.to_review)


def _fingerprints(repository: GraphRepository) -> dict[str, tuple]:
    """Kind, title, text and outgoing links of each model element, requirement and test case, by identifier."""
    reviewed = {rdf_type for rdf_type, kind in KINDS.items() if kind in review_tool.CHANGEABLE}
    names = identifiers(repository)
    links: dict[str, set[tuple[str, str]]] = {}
    for subject, predicate, target in repository.query(_LINKS):
        if subject in names and target in names:
            links.setdefault(names[subject], set()).add((str(predicate), names[target]))
    return {
        str(identifier): (KINDS[rdf_type], str(title or ""), str(text or ""), frozenset(links.get(str(identifier), ())))
        for _, identifier, rdf_type, title, text in repository.query(_ARTIFACTS)
        if rdf_type in reviewed
    }
