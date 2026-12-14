# Elarith


![CI](https://github.com/santhoshsharrma/elarith/actions/workflows/ci.yml/badge.svg)


**`git diff` for LLM prompts.** Compare prompt edits or model swaps side-by-side in your terminal—with word-level diffs, latency & cost deltas, deterministic assertions, and Markdown PR reports.

![elarith demo](assets/demo.png)

## Why `elarith`?

Tweaking a system prompt or switching to a cheaper model shouldn't require copy-pasting into browser tabs or setting up a heavy web dashboard.

- **Side-by-side word diffs** right in your terminal
- **100+ models out of the box** via LiteLLM (OpenAI, Gemini, Anthropic, local Ollama, etc.)
- **Latency & cost tracking** (`Latency Δ` and `Cost Δ` per test case)
- **Built-in assertions** (`valid_json`, `contains:`, `not_contains:`)
- **CI-ready** — exits with code `1` on candidate regressions and exports `report.md` for GitHub PRs

## Quickstart

```bash
pip install elarith
# or with uv
uv tool install elarith
