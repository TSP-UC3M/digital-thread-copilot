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

On Windows, if an application control policy blocks a compiled module of the chat (message `DLL load failed while importing cygrpc`), start it with Docker as above.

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

1. The steps of the agent: one folded step per tool called on the graph. Its title says what the tool was asked and what it found (for example `trace GPCA-ME09: 3 linked artifacts`); unfold it to read its arguments and its full result. A refused call is shown as an error.
2. The answer. Each identifier in it is a link to its section of the page [Case study artifacts](case-study.md) of this site (`GPCA-R..` requirements, `GPCA-ME..` model elements, `GPCA-T..` test cases, `GPCA-T..-RES` results), which lists its text and its links.
3. **Trace**: the links that the tools returned for this answer, written as chains from model element to requirement to test case to result, for example `GPCA-R05 -verified by-> GPCA-T06 -result-> GPCA-T06-RES (not-run)`. A link is written only when a tool returned it; for an impact question, the tool returns the affected artifacts without the path, so the chain says `-affects->`.
4. **Cited artifacts**: the identifiers the answer rests on, also linked.
5. **Picture of the subgraph** (plan step H9): the same artifacts and links, drawn in one column per kind (model element, requirement, test case, test result, each with its own shape and colour). The artifacts the tools were asked about have a thicker border; a test result shows its recorded status; the links of an impact question are dashed, since the tool gives no path.
6. When the guardrail rejected an answer of the model (an identifier that no tool returned, or no identifier at all), a last line in italics says whether the model was asked once more or the answer was replaced by the fixed reply "No supporting artifact found." ([ADR-0016](adr/0016-guardrail-against-ungrounded-identifiers.md)). The trace is written from the accepted answer only, and not at all after the fixed reply.

Answer to S1 (traceability, tool `trace`): the trace, the cited artifacts and the picture of the subgraph.

![Web chat: trace and picture of the subgraph for GPCA-ME09](images/web-chat-subgraph-trace.png)

Answer to S3 (recorded result, tool `test_results`): requirement, test case and its last recorded result.

![Web chat: trace and picture of the subgraph for GPCA-R05](images/web-chat-subgraph-results.png)

Answer to S2 (impact, tool `impact`): the affected artifacts, linked from the changed one by dashed links; the links that skip a column pass above the artifacts.

![Web chat: picture of the subgraph of an impact question on GPCA-ME04](images/web-chat-subgraph-impact.png)

## Limits of this version

- One question at a time: the chat does not keep the context of earlier questions.
- The chat reads the graph only; writing a generated test case after confirmation is not offered in the chat yet.
- Files cannot be attached to a question: the copilot answers from the graph of the case study only.
- The links of the identifiers point to the published site: they need a network connection, even when the chat runs in replay mode.
