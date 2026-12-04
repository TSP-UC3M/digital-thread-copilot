# User guide

How an engineer uses the web chat of the copilot (plan step H8, requirement FR-UI-01): starting it, asking a question on the digital thread of the GPCA infusion pump, and reading the answer. The page is completed at plan step J1.

## Start the web chat

With Docker, from the root of the repository (see the [operations guide](operations.md)):

```bash
docker compose up --build --wait
```

Without Docker, in the development environment of the repository (`python scripts/dev.py install` done):

```bash
dtc serve
```

Then open <http://localhost:8000/>. `dtc serve --host 0.0.0.0 --port 8080` listens on another address or port.

By default the copilot runs in replay mode: it serves the answers recorded from a live model, runs their tool calls again on the current graph, and needs no credential and no network. A live model is chosen with the `DTC_*` environment settings (table in `src/digital_thread_copilot/llm/__init__.py`, [ADR-0010](adr/0010-llm-access-and-replay-mode.md)).

## Ask a question

On an empty chat, the questions of the demonstration scenario are suggested; click one or type a question. Three kinds of questions are expected:

| Kind | Example |
| --- | --- |
| Traceability | Component GPCA-ME09: which requirements is it responsible for? |
| Impact | If component GPCA-ME04 changes, which test cases are affected? |
| Coverage | Is requirement GPCA-R12 verified by any test case? |

In replay mode, only the recorded questions have an answer; another question gets a message that says so and points to the suggested questions. When the copilot cannot answer for another reason (for example a live model that does not respond), the chat says so in one line; the details are in the log of the server.

## Read the answer

1. The steps of the agent: each tool called on the graph, with its arguments and its result, folded above the answer. A refused call is shown as an error.
2. The answer, then the line **Cited artifacts** with the identifiers it rests on (`GPCA-R..` requirements, `GPCA-ME..` model elements, `GPCA-T..` test cases, `GPCA-T..-RES` results).
3. When the guardrail rejected an answer of the model (an identifier that no tool returned, or no identifier at all), a last line in italics says whether the model was asked once more or the answer was replaced by the fixed reply "No supporting artifact found." ([ADR-0016](adr/0016-guardrail-against-ungrounded-identifiers.md)).

## Limits of this version

- One question at a time: the chat does not keep the context of earlier questions.
- The chat reads the graph only; writing a generated test case after confirmation is not offered in the chat yet.
- Files cannot be attached to a question: the copilot answers from the graph of the case study only.
