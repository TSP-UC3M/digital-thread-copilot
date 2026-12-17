"""Web chat of the copilot (plan step H8, FR-UI-01, ADR-0007): a thin Chainlit adapter.

The package holds presentation only (ADR-0017: `ui` imports `copilot`, nothing else of the project). The
composition root (`digital_thread_copilot.__main__`, command `dtc serve`) builds the agent, the guardrail and the
model, and hands the question callable to `ui.server.serve`, with the working copy of the case study that drafts
and writes the proposals confirmed in the chat (decision H8-W2).

- `render`: turns a guarded answer into what the chat shows (tool steps, answer, trace, cited artifacts, links to
  the case study artifacts page); no Chainlit.
- `subgraph`: the artifacts and links returned by the tools of the accepted turn, and their chains; no Chainlit.
- `picture`: the SVG picture of that subgraph (plan step H9); no Chainlit.
- `assets`: logo, favicon, theme and colours of the artifact kinds.
- `chat`: the Chainlit handlers (suggested questions, one message in, tool steps, the answer and its picture out;
  a proposal shown with Confirm and Cancel; `/review` shows the report of a change review, plan step X18).
- `app`: the file that Chainlit loads; it only imports `chat`.
- `server`: writes the look of the chat in the application folder and starts the Chainlit server.
"""
