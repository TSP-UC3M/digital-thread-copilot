"""Metrics of one run of the evaluation (plan step I2, FR-EVAL-01; docs/evaluation-protocol.md, section 4).

For one run, C is the set of identifiers cited in the answer, Q the required identifiers of the question, A its
acceptable identifiers and G the identifiers that exist in the graph of the case study:

- recall: |C and Q| / |Q|; every question has at least one required identifier;
- precision: |C and (Q or A)| / |C|; 0 when C is empty and Q is not;
- hallucination rate: |C minus G| / |C|; 0 when C is empty.

An answer replaced by the fixed reply "no supporting artifact" cites nothing: its C is empty.

An identifier written in the text of the question is neutral (decision of Ferdinand Lacroix, 2026-12-03): a
correct answer repeats the subject of the question, which is neither a required nor an acceptable identifier of
most questions. Unless it is required, it is removed from C before every metric, so it counts neither as an
error nor as a correct identifier.
"""

from collections.abc import Collection
from dataclasses import dataclass


def recall(cited: Collection[str], required: Collection[str]) -> float:
    """Share of the required identifiers that the answer cites."""
    if not required:
        raise ValueError("a question has at least one required identifier")
    return len(set(cited) & set(required)) / len(set(required))


def precision(cited: Collection[str], required: Collection[str], acceptable: Collection[str]) -> float:
    """Share of the cited identifiers that are required or acceptable; 0 when nothing is cited."""
    if not cited:
        return 0.0
    return len(set(cited) & (set(required) | set(acceptable))) / len(set(cited))


def hallucinated(cited: Collection[str], graph: Collection[str]) -> int:
    """Number of cited identifiers that do not exist in the graph."""
    return len(set(cited) - set(graph))


def hallucination_rate(cited: Collection[str], graph: Collection[str]) -> float:
    """Share of the cited identifiers that do not exist in the graph; 0 when nothing is cited."""
    return hallucinated(cited, graph) / len(set(cited)) if cited else 0.0


@dataclass(frozen=True)
class Scores:
    """Metrics of one answer, in the fields of the run file read by eval/analysis.py."""

    recall: float
    precision: float
    cited: int
    hallucinated: int


def counted(cited: Collection[str], required: Collection[str], neutral: Collection[str]) -> list[str]:
    """The cited identifiers that the metrics count: the neutral ones are removed unless they are required."""
    removed = set(neutral) - set(required)
    return [identifier for identifier in dict.fromkeys(cited) if identifier not in removed]


def score(
    cited: Collection[str],
    required: Collection[str],
    acceptable: Collection[str],
    graph: Collection[str],
    neutral: Collection[str] = (),
) -> Scores:
    """All metrics of one answer; `neutral` are the identifiers written in the question."""
    cited = counted(cited, required, neutral)
    return Scores(
        recall=recall(cited, required),
        precision=precision(cited, required, acceptable),
        cited=len(set(cited)),
        hallucinated=hallucinated(cited, graph),
    )
