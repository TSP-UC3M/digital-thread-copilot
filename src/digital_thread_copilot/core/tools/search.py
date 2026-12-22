"""Search tool (FR-TOOL-01): the artifacts whose identifier, title or text match a text query.

Deterministic ranking: an artifact named in the query by its identifier comes first; then the score is the
number of distinct query words found in its title (split at capitals: "AirInLine" gives "air in line") and
its text. A hyphenated word that is not an identifier of the graph stays a query word ("over-infusion"). A
query word matches a word of the artifact that starts with it ("alarm" matches "alarms"), or, for artifact
words of 4 letters or more, that it starts with ("alarms" matches "alarm"). Ties are broken by identifier.
Common English words are ignored.
"""

import re

from digital_thread_copilot.core.graph import GraphRepository
from digital_thread_copilot.core.tools.artifacts import IDENTIFIER, KIND, KINDS, ToolError, find

NAME = "search"
DESCRIPTION = (
    "Find the artifacts (by default the requirements) whose identifier, title or text match a text query. "
    "Returns identifiers, titles and texts, best match first. One call searches one query in one kind: to find "
    "several artifacts, or artifacts of several kinds, call it once per query or once per kind (for example "
    "kind model_element after kind requirement), then pass the identifiers found to the other tools."
)
_ANY = "any"
INPUT_SCHEMA = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "title": "search input",
    "type": "object",
    "properties": {
        "query": {"type": "string", "minLength": 1, "maxLength": 200, "description": "Words or identifiers"},
        "kind": {
            "enum": [*sorted(set(KINDS.values()) - {"test_result"}), _ANY],
            "default": "requirement",
            "description": "Kind of artifact to search; 'any' searches requirements, model elements and tests",
        },
        "limit": {"type": "integer", "minimum": 1, "maximum": 50, "default": 10},
    },
    "required": ["query"],
    "additionalProperties": False,
}
OUTPUT_SCHEMA = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "title": "search output",
    "type": "object",
    "properties": {
        "query": {"type": "string"},
        "results": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "id": IDENTIFIER,
                    "kind": KIND,
                    "title": {"type": "string"},
                    "text": {"type": "string"},
                    "score": {"type": "integer", "minimum": 1},
                },
                "required": ["id", "kind", "title", "text", "score"],
                "additionalProperties": False,
            },
        },
    },
    "required": ["query", "results"],
    "additionalProperties": False,
}
_STOP_TEXT = (
    "a about all an and any are as at be by do does for from has have how if in is it its of on or shall "
    "that the their them there these this to was what when which while who with"
)
STOP_WORDS = frozenset(_STOP_TEXT.split())
_ALL = "SELECT DISTINCT ?id WHERE { ?node dcterms:identifier ?id }"
_IDENTIFIER_IN_TEXT = re.compile(r"\b[A-Za-z][A-Za-z0-9]*(?:-[A-Za-z0-9]+)+\b")


def words(text: str) -> list[str]:
    """Lower-case words of `text`, a title in CamelCase split at its capitals."""
    spaced = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", " ", text)
    return re.findall(r"[a-z0-9]+", spaced.lower())


def matches(term: str, word: str) -> bool:
    """`term` of the query matches `word` of an artifact: one is the start of the other (see the module)."""
    return word.startswith(term) or (len(word) >= 4 and term.startswith(word))


def run(repository: GraphRepository, query: str, kind: str = "requirement", limit: int = 10) -> dict:
    kinds = tuple(sorted(set(KINDS.values()) - {"test_result"})) if kind == _ANY else (kind,)
    known = {str(identifier) for (identifier,) in repository.select(_ALL)}
    named = {match.upper() for match in _IDENTIFIER_IN_TEXT.findall(query) if match.upper() in known}
    rest = _IDENTIFIER_IN_TEXT.sub(lambda match: " " if match.group().upper() in named else match.group(), query)
    terms = sorted({word for word in words(rest) if len(word) > 1 and word not in STOP_WORDS})
    results = []
    for identifier in sorted(known):
        try:
            artifact = find(repository, identifier)
        except ToolError:  # a node of another kind (not a requirement, model element, test case or result)
            continue
        if artifact.kind not in kinds:
            continue
        vocabulary = set(words(f"{artifact.title} {artifact.text}"))
        score = sum(1 for term in terms if any(matches(term, word) for word in vocabulary))
        if artifact.id in named:
            score += 100
        if score:
            results.append({**artifact.summary(), "score": score})
    results.sort(key=lambda result: (-result["score"], result["id"]))
    return {"query": query, "results": results[:limit]}
