---
status: v2
---

# Spike: forcing a tool call with `tool_choice`

Plan step A0 of version 2 (scenario A, agent quality on aggregate questions), 2026-12-16. Question: can the
copilot force the model to call a tool, with `tool_choice` set to `required` (or an equivalent), through the
GitHub Copilot SDK 1.0.34 pinned in `requirements-dev.txt`, with qwen3:8b on Ollama and with GitHub Copilot
`auto`? If it can, step A3 wires it in `src/digital_thread_copilot/llm/live.py`.

## Answer

No, not through the SDK. The SDK has no setting for it, its runtime does not send the field, and Ollama does
not read it. Step A3 does not wire `tool_choice` in `llm/live.py`; scenario A relies on the tool descriptions
(A1), the coverage matrix tool (A2) and worked examples in the system message (A3).

## Evidence

| Question | Finding | How it was checked |
| --- | --- | --- |
| Does the SDK expose `tool_choice`? | No. `CopilotClient.create_session` takes 101 named arguments, none of them `tool_choice`, and no `**kwargs`; `send` and `send_and_wait` take none either. The package source has no occurrence of `tool_choice` or `toolChoice`. The nearest setting is `allow_multiple_tool_calls`, described by the SDK as "a provider hint, not an execution guarantee". | `inspect.signature` on the installed package (`github-copilot-sdk` 1.0.34), and a search of its source |
| Does the SDK runtime send `tool_choice` to the provider? | No. Through a recording proxy, one session per API, as `llm/live.py` builds it (our tool only, system message replaced): the request to `/v1/chat/completions` carried the fields `messages`, `model`, `tools`; the request to `/v1/responses` carried `input`, `instructions`, `model`, `parallel_tool_calls`, `prompt_cache_key`, `reasoning`, `store`, `tools`. No `tool_choice` in either. | Spike script, Copilot CLI runtime 1.0.112 (the version the SDK 1.0.34 downloads), in front of a local stub of the OpenAI-compatible API on Linux, 2026-12-16 |
| Does Ollama read `tool_choice`? | No, on both APIs. Its documentation lists `tool_choice` as not supported on `/v1/chat/completions`. In the source of Ollama 0.40.18 (the version of the evaluation), the request structures of `/v1/chat/completions` and `/v1/responses` have no `tool_choice` field, so the field is dropped when the JSON is decoded, and every `/v1/responses` answer reports `"tool_choice": "auto"` whatever was asked. | [Ollama OpenAI compatibility, v0.40.18](https://github.com/ollama/ollama/blob/v0.40.18/docs/api/openai-compatibility.mdx), [`openai/openai.go`](https://github.com/ollama/ollama/blob/v0.40.18/openai/openai.go) and [`openai/responses.go`](https://github.com/ollama/ollama/blob/v0.40.18/openai/responses.go) at the tag v0.40.18 |
| What does qwen3:8b do with `tool_choice: "required"` sent directly to Ollama? | It does not call the tool. On a prompt that needs no tool ("Reply with the single word: hello."), with one tool offered, the tool was called in 0 of 3 runs for each value of `tool_choice` (absent, `required`, `none`), on both APIs: the same behaviour whatever was asked, as expected when the field is dropped. Each run answered "hello". | Spike script, part "Ollama called directly", Ollama 0.40.21 with qwen3:8b on the computer that serves the evaluation (Windows 11), 2026-12-16; the same run confirmed through the recording proxy that the SDK runtime sends no `tool_choice` on either API |
| GitHub Copilot `auto` | Same SDK, so no way to ask for it from the copilot. Whether the runtime sends `tool_choice` to GitHub in its own requests is not measured: the runtime is a closed binary and its traffic to GitHub is encrypted. | |

## Consequence for step A3

- `llm/live.py` stays as it is: there is no argument to pass. Going around the SDK (calling Ollama directly)
  would not help either, since Ollama drops the field, and it would leave the architecture of ADR-0002.
- A forced first call would not fix the failures of v1.0.0 anyway: the agent made one tool call in each of the
  60 runs of configuration C ([improvements after the defense](v2-after-defense.md)), and on Q16 and Q20 that
  call was made but was not enough ([results per question](../evaluation/per-question.md)); `required` forces
  at least one call, not several.
- The levers kept for scenario A are those of the plan: descriptions that say when to call a tool several
  times (A1), one tool that returns the whole coverage matrix in a single call (A2), and worked examples in the
  system message (A3).
