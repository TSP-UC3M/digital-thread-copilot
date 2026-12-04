"""Web chat of the copilot (plan step H8, FR-UI-01, ADR-0007): a thin Chainlit adapter.

The package holds presentation only (ADR-0017: `ui` imports `copilot`, nothing else of the project). The
composition root (`digital_thread_copilot.__main__`, command `dtc serve`) builds the agent, the guardrail and the
model, and hands the question callable to `ui.server.serve`.

- `render`: turns a guarded answer into what the chat shows (tool steps, answer, cited artifacts); no Chainlit.
- `chat`: the Chainlit handlers (suggested questions, one message in, tool steps and the answer out).
- `app`: the file that Chainlit loads; it only imports `chat`.
- `server`: starts the Chainlit server with the handlers configured.
"""
