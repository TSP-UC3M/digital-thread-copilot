---
status: accepted
date: 2026-11-29
decision-makers: Ferdinand Lacroix
---

# Ontology vocabulary: local terms mapped to OSLC

## Context and Problem Statement

The digital thread graph (ADR-0003) needs a vocabulary for requirements, model elements, test cases,
test results and the satisfies, verifies and depends-on links between them. Objective OE2 of the
[problem statement](../00-planteamiento.md) asks for an ontology in OWL 2 aligned with OSLC RM and QM 2.1.
OSLC Requirements Management 2.1
and Quality Management 2.1 (OASIS Standards) already name most of these notions, but with other words
and directions: OSLC calls "validates" what the course and SysML v2 call "verifies", and its satisfy link
goes from the requirement to what satisfies it. Should the graph use local terms mapped to OSLC, or the
OSLC terms directly?

## Decision Drivers

- Alignment with OSLC RM and QM 2.1, required by objective OE2.
- Same relation names as the course, SysML v2 and the requirements (satisfies, verifies, depends on).
- Domain and range that the SHACL shapes of step E2 can check.
- As few terms as possible to explain at the defense.

## Considered Options

- Local terms (`dtc:`) mapped to OSLC with subclass, subproperty and inverse links
- OSLC terms directly, no local class or property

## Decision Outcome

Chosen option: "Local terms mapped to OSLC", because it keeps the three relation names of the course
and of SysML v2, gives each property a domain and a range, and stays aligned with OSLC through the
mapping, which the generated page `docs/04-ontology.md` lists term by term.

### Consequences

- Good, because the ingestion, the queries and the copilot use one direction per link, the one of SysML v2
  (element satisfies requirement, test case verifies requirement).
- Good, because terms that OSLC or Dublin Core already define (identifier, title, description, source,
  status of a result) are reused as they are, without a local copy.
- Bad, because a tool that reads OSLC only sees the OSLC terms after RDFS reasoning over the mapping;
  the project does not run that reasoning (the shapes are validated without inference, step E2).
- Bad, because `dtc:dependsOn` has no OSLC counterpart: OSLC RM has no generic dependency link.

### Confirmation

`tests/unit/test_ontology_load.py` checks that every local term has an English label and comment and
that the competency questions answer on the example graph; `tests/unit/test_ontology_page.py` checks that
the mapping table has at least 5 rows and that the page is up to date.

## Pros and Cons of the Options

### Local terms mapped to OSLC

- Good, because: vocabulary of the course and of SysML v2; domain and range under our control.
- Bad, because: about 10 more terms to explain; the mapping must be kept up to date.

### OSLC terms directly

- Good, because: no local vocabulary; standard terms only.
- Bad, because: "validates" instead of "verifies"; the satisfy link goes the other way, so ingestion and
  queries invert it; OSLC gives no domain or range to check with SHACL.

## More Information

- Plan step E1 (#38). Decided by Ferdinand Lacroix on 2026-11-29 from the two options above, prepared with
  an AI assistant (see [AI usage](../ai-usage.md)); the options come from the drafts of 2026-11-17.
- Vocabularies read on 2026-11-17: OSLC Requirements Management 2.1 (OASIS Standard, 2021-06-21) and
  OSLC Quality Management 2.1 (OASIS Standard, 2022-01-19).
