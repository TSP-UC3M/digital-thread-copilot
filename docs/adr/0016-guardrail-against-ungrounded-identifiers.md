---
status: accepted
date: 2026-12-03
decision-makers: Ferdinand Lacroix
consulted: Séléné Colle Conte, Elio Bonnenfant
---

# Guardrail against answers that cite identifiers without tool evidence

## Context and Problem Statement

In the spike, an available tool was not always called (1 case in 3 with reasoning on), and the answer then invented artifact identifiers. Objective OE4 requires that every answer cites existing identifiers.

## Decision Drivers

- An invented identifier must never reach the user.
- The rule must not depend on one model provider.
- The hallucination metric must still measure the approach: it is computed before and after the guardrail.

## Considered Options

- (a) Reject an answer that contains identifiers when no tool was called in the turn
- (b) Reject an answer unless every identifier it cites appears in the tool results of the same turn
- (c) Force a tool call through the model API
- (d) On rejection, retry once with an explicit instruction, then return the fixed reply "no supporting artifact"

## Decision Outcome

Chosen option: (b) combined with (d) (decision H3-G, Ferdinand Lacroix, 2026-12-02). An answer is accepted only if every identifier it cites appears in the results of the tools called in the same turn; otherwise the agent is asked once more, with an instruction that names the rejected identifiers, and if that answer is rejected too the fixed reply "No supporting artifact found." is returned. An answer must also cite at least one identifier or be the fixed reply (FR-AGT-02), so an out-of-scope question ends with the fixed reply (FR-GRD-03). (a) alone is not kept because it lets an invented identifier through next to a real tool call; (c) is excluded because the local endpoint has no `tool_choice`.

The checks are a chain of validators (Chain of Responsibility, [ADR-0017](0017-architectural-style-and-design-patterns.md)) in `copilot.guardrail`: an answer cites an identifier, then every cited identifier is in the successful tool results of its turn. An identifier returned by a tool exists in the graph, so the chain also enforces FR-GRD-01. The write confirmation is not in this chain: it is the Command pattern of `copilot.commands`.

### Consequences

- Good, because an identifier that no tool returned in the turn never reaches the user, whatever the model provider.
- Good, because the raw answer of every turn is kept, so the evaluation reads precision and hallucination rate before the guardrail and reports them after it.
- Bad, because a rejected answer costs one more model call; a question with no supporting artifact always costs two.
- Bad, because an identifier the user wrote in the question and the model repeats is rejected when no tool returned it in the turn.
- The guardrail applies to the copilot only: the reference configurations of the evaluation have no tool, so their answers are measured raw.

### Confirmation

Under trigger H (decision H3-T), 3 of the 5 tests of step H3 are written: an answer citing a non-existent identifier is blocked (FR-GRD-01), without confirmation the repository is unchanged (FR-GRD-02), and an out-of-scope question gets the fixed reply (FR-GRD-03). FR-GRD-04 and NFR-SEC-02 stay as placeholders (In progress in the verification matrix). The functional smoke test checks that the 5 recorded answers of step H2 pass the guardrail at the first turn.

## Pros and Cons of the Options

### (a) Reject an answer that contains identifiers when no tool was called in the turn

- Good, because: Simple.
- Bad, because: Lets through an invented identifier next to a real tool call.

### (b) Reject an answer unless every identifier it cites appears in the tool results of the same turn

- Good, because: Covers (a) and partial inventions.
- Bad, because: Needs a reliable extraction of identifiers from the answer.

### (c) Force a tool call through the model API

- Good, because: No post-check.
- Bad, because: Not portable: the local endpoint used in the spike does not support `tool_choice`.

### (d) On rejection, retry once with an explicit instruction, then return the fixed reply "no supporting artifact"

- Good, because: Recovers some answers.
- Bad, because: One more model call in the worst case.

## More Information

- Decision identifier in the project plan: H3-G. Submitted to the team on 2026-11-16; decided on 2026-12-02; status set to accepted in the pull request of step H3.
- Requirements concerned: FR-GRD-01 to FR-GRD-04, NFR-SEC-02. Identifiers are those of the project requirements v3 of Practica 1; they are rebaselined in step C1.
