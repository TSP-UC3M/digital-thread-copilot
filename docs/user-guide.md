# User guide

How an engineer uses the web chat of the copilot (plan step H8, requirement FR-UI-01): starting it, asking a question on the digital thread of the GPCA infusion pump, reading the answer, and confirming a drafted test case.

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

Then open <http://localhost:8000/>. `dtc serve --port 8080` listens on another port. <span class="v3">The chat has no login: both commands answer only on the computer that runs them. `--host 0.0.0.0` would open it to every device of the network, so use it only on a network you trust.</span>

By default the copilot runs in replay mode: it serves the answers recorded from a live model, runs their tool calls again on the current graph, and needs no credential and no network. A live model is chosen with the `DTC_*` environment settings (table in `src/digital_thread_copilot/llm/__init__.py`, [ADR-0010](adr/0010-llm-access-and-replay-mode.md)).

## Ask a question

On an empty chat, the questions of the demonstration scenario are suggested; click one or type a question. Three kinds of questions are expected:

| Kind | Example |
| --- | --- |
| Traceability | Component GPCA-ME09: which requirements is it responsible for? |
| Impact | If component GPCA-ME04 changes, which test cases are affected? |
| Coverage | Is requirement GPCA-R12 verified by any test case? |

In replay mode, only the recorded questions have an answer; another question gets a message that says so and points to the suggested questions. When the copilot cannot answer for another reason (for example a live model that does not respond), the chat says so in one line; the details are in the log of the server.

## Ask for an architecture or a traceability report

The engineer chooses the mode of each message. A message that starts with `/architecture` is answered with the generation tools of the copilot (plan step H5, decision H5-T); `/draft` followed by a requirement drafts a test case without a model (section [Draft a test case and confirm it](#draft-a-test-case-and-confirm-it)); any other message is a question on the graph, as above.

| Message | Example | What the copilot does |
| --- | --- | --- |
| `/architecture` and a request of architecture | `/architecture Propose an architecture for GPCA-R01, GPCA-R02 and GPCA-R03.` (also suggested on an empty chat) | Reads the requirements with its tools, proposes the parts that satisfy them, and checks the SysML v2 snippet before showing it: it parses with 0 error with the parser of the model, every requirement exists and is satisfied by at least one part, no name is already used in the model. New parts take the next model element identifier of the model (`GPCA-ME19`, `GPCA-ME20`, ...). |
| `/architecture` and a request of report | `/architecture Write the traceability report of GPCA-R01, GPCA-R03 and GPCA-R05.` | Lists, for each requirement, the model elements that satisfy it, the test cases that verify it and their last recorded result, as a Markdown table. Nothing to confirm. |

A proposal of architecture is shown as a SysML v2 snippet with Confirm and Cancel, like a drafted test case: nothing is written until the engineer confirms it. Confirmed, it is added at the end of the package of the model of the working copy (`model/gpca.sysml`, never `data/gpca`): one part definition and one part per proposed component, and one `satisfy` per requirement and component; the copy is ingested again, so the next answers see the new parts and their links, and a second proposal takes the identifiers after them.

In replay mode, only the recorded request has an answer: `/architecture Propose an architecture for GPCA-R01, GPCA-R02 and GPCA-R03.`, recorded with GitHub Copilot `auto` (the model that served it is named in the recording), not with the model of the other recorded questions. Another request needs a live model.

Limit: with qwen3:8b served by Ollama, the request of architecture does not succeed (3 tries on 2026-12-06): the model reads the requirements, then the turn ends without a proposal and the copilot gives the fixed reply. Whether the call of `propose_architecture` was not decoded or the model gave up is not known, because the copilot replaces an empty answer by the fixed reply. Use a model of a GitHub Copilot plan or another provider for this request.

## Review a change { .v3 }

`/review` followed by the artifacts that changed, for example `/review GPCA-ME03 GPCA-R01`, lists for each of them the model elements, requirements and test cases it affects, then the test cases to run again and the requirements left without a test. `/review` alone compares the working copy with the case study and reviews what differs. It writes nothing.
{ .v3 }

No review is recorded, so this command needs a live model: in replay mode the chat says that it has no answer. `/review` alone still lists the changes it found.
{ .v3 }

## Read the answer

1. The steps of the agent: one folded step per tool called on the graph. Its title says what the tool was asked and what it found (for example `trace GPCA-ME09: 3 linked artifacts`); unfold it to read its arguments and its full result. A refused call is shown as an error.
2. The answer. Each identifier in it is a link to its section of the page [Case study artifacts](case-study.md) of this site (`GPCA-R..` requirements, `GPCA-ME..` model elements, `GPCA-T..` test cases, `GPCA-T..-RES` results), which lists its text and its links.
3. **Trace**: the links that the tools returned for this answer, written as chains from model element to requirement to test case to result, for example `GPCA-R05 -verified by-> GPCA-T06 -result-> GPCA-T06-RES (passed)`. A link is written only when a tool returned it; for an impact question, the tool returns the affected artifacts without the path, so the chain says `-affects->`.
4. **Cited artifacts**: the identifiers the answer rests on, also linked.
5. **Picture of the subgraph** (plan step H9): the same artifacts and links, drawn in one column per kind (model element, requirement, test case, test result, each with its own shape and colour). The artifacts the tools were asked about have a thicker border; a test result shows its status, computed when the tool ran the test case; the links of an impact question are dashed, since the tool gives no path.
6. When the guardrail rejected an answer of the model (an identifier that no tool returned, or no identifier at all), a last line in italics says whether the model was asked once more or the answer was replaced by the fixed reply "No supporting artifact found." ([ADR-0016](adr/0016-guardrail-against-ungrounded-identifiers.md)). The trace is written from the accepted answer only, and not at all after the fixed reply.

Answer to S1 (traceability, tool `trace`): the trace, the cited artifacts and the picture of the subgraph.

![Web chat: trace and picture of the subgraph for GPCA-ME09](images/web-chat-subgraph-trace.png)

Answer to S3 (result computed by the tool `test_results`, which runs the test case on the reference model of the pump): requirement, test case and its result.

![Web chat: trace and picture of the subgraph for GPCA-R05](images/web-chat-subgraph-results.png)

Answer to S2 (impact, tool `impact`): the affected artifacts, linked from the changed one by dashed links; the links that skip a column pass above the artifacts.

![Web chat: picture of the subgraph of an impact question on GPCA-ME04](images/web-chat-subgraph-impact.png)

## Draft a test case and confirm it

The chat never writes to the files of the repository. At start, `dtc serve` copies the case study (`data/gpca`) to a working copy, `gpca` in the application folder of the chat (`DTC_UI_ROOT`, by default a folder of the system temporary directory), and serves the graph of this copy; a copy left by an earlier start is replaced, so each start begins from the files of the repository.

1. Type `/draft` followed by a requirement, for example `/draft GPCA-R12` (also suggested on an empty chat). The copilot drafts a test case with the tool `draft_test_case` (plan step H4), checked against the schema of the test case file; no model is needed, so it works in replay mode. A requirement that already has a test case, or whose text cannot give the steps, gets one line that says why, and nothing is proposed.
2. The chat shows the draft as it will be written (identifier, title, the requirement it verifies, given, when, then), then asks with two buttons, **Confirm** and **Cancel** (requirement FR-GRD-02).
3. **Cancel**, or no answer within 10 minutes: nothing is written. **Confirm**: the draft is appended to the test case file of the working copy, the write is logged, the copy is ingested again and the agent is rebuilt on the new graph. The first draft is `GPCA-T13`, the next one `GPCA-T14`.
4. The tools of the next questions see the new test case: after confirming the draft for GPCA-R12, ask "Is requirement GPCA-R12 verified by any test case?" and unfold the step `test_results GPCA-R12`: it lists `GPCA-T13`.

The same two buttons appear under an answer when the agent itself proposes a write (for example a proposal of architecture, plan step H5): every proposal goes through the same confirmation.

Known limit in replay mode: the answer text is the recorded one and does not change with the graph. The tool steps and the trace read the new graph, the answer text does not; the next answer shows the new test case in its text only with a live model (for example `qwen3:8b` on Ollama, see the `DTC_*` settings).

## Limits of this version

- One question at a time: the chat does not keep the context of earlier questions.
- The working copy is shared by every chat open on the same server, and it is lost when the server restarts (it is copied again from `data/gpca`).
- Files cannot be attached to a question: the copilot answers from the graph of the case study only.
- The links of the identifiers point to the published site: they need a network connection, even when the chat runs in replay mode.
