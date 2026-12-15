# Elarith

[![CI](https://github.com/santhoshsharrma/elarith/actions/workflows/ci.yml/badge.svg)](https://github.com/santhoshsharrma/elarith/actions/workflows/ci.yml)
[![PyPI version](https://img.shields.io/pypi/v/elarith.svg)](https://pypi.org/project/elarith/)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)

**`git diff` for LLM prompts — compare outputs, latency, and cost side by side in your terminal.**

Try it in 5 seconds with zero API keys:

```bash
uvx elarith run --demo
```

![Elarith side-by-side terminal diff](assets/demo.png)

---

## Why Elarith?

Editing a system prompt or swapping models shouldn't mean copy-pasting into a chat UI and guessing if things improved. Small prompt tweaks routinely break JSON formatting, double latency, or introduce subtle hallucinations.

`elarith` runs your **baseline** and **candidate** prompts in parallel across any provider supported by [LiteLLM](https://docs.litellm.ai/) (OpenAI, Gemini, Anthropic, Ollama, and more), highlights word-level output diffs in your terminal, checks deterministic assertions, and exits non-zero on regressions so you can wire it straight into CI.

---

## Quick Start

### 1. Try the Offline Demo (No Setup)

See the word-level diff table, latency/cost deltas, and Markdown report export immediately:

```bash
uvx elarith run --demo
uvx elarith run --demo --export report.md
```

### 2. Install

Run on demand with `uvx`, or install globally as a CLI tool:

```bash
# Recommended: install globally with uv
uv tool install elarith

# Or install with pip
pip install elarith
```

*(If `elarith` isn't on your `PATH` after `uv tool install`, run `uv tool update-shell` and restart your shell.)*

### 3. Scaffold & Run Your Own Suite

```bash
# Create a starter elarith.toml
elarith init

# Export your provider key (or use a local Ollama model)
export OPENAI_API_KEY="sk-..."

# Run baseline vs. candidate in parallel
elarith run

# Export a Markdown summary for a PR or review
elarith run --export report.md
```

---

## Configuration (`elarith.toml`)

`elarith init` generates a ready-to-edit `elarith.toml`:

```toml
concurrency = 5

[baseline]
model = "openai/gpt-4o-mini"
system = "You are a concise support agent. Reply in valid JSON."
temperature = 0.0

[candidate]
model = "openai/gpt-4o"
system = "You are a concise support agent. Reply in valid JSON with keys: answer, confidence."
temperature = 0.0

[[cases]]
name = "refund_policy"
input = "Can I get a refund after 45 days?"
assert = ["valid_json", "not_contains:guaranteed"]

[[cases]]
name = "billing_error"
input = "I was charged twice this month."
assert = ["valid_json"]
```

### Config Reference

| Key | Scope | Required | Default | Description |
| :--- | :--- | :---: | :---: | :--- |
| `concurrency` | Top-level | No | `5` | Max concurrent LLM requests via `asyncio.Semaphore`. |
| `model` | `[baseline]` / `[candidate]` | Yes | — | Any LiteLLM model string (e.g., `openai/gpt-4o`, `gemini/gemini-2.5-flash`, `ollama/llama3.2`). |
| `system` | `[baseline]` / `[candidate]` | No | `""` | System prompt sent before each test case. |
| `temperature` | `[baseline]` / `[candidate]` | No | `None` | Sampling temperature passed to the provider. |
| `name` | `[[cases]]` | Yes | — | Case identifier shown in diff headers and summary tables. |
| `input` | `[[cases]]` | Yes | — | User prompt sent to both baseline and candidate. |
| `assert` | `[[cases]]` | No | `[]` | List of deterministic assertions evaluated on both outputs. |

### Supported Assertions

* `valid_json` — Fails if the response is not valid JSON.
* `contains:<text>` — Fails if `<text>` is missing from the response.
* `not_contains:<text>` — Fails if `<text>` appears in the response.

---

## CLI Reference

```text
elarith init [PATH]          Create a starter elarith.toml (default: ./elarith.toml)
elarith run [OPTIONS]        Run baseline vs. candidate evaluation
  -c, --config PATH          Path to TOML config (default: elarith.toml)
  -e, --export PATH          Write Markdown summary table to PATH
  --demo                     Run offline sample comparison with zero API keys
```

### Exit Codes (CI-Ready)

| Code | Meaning |
| :---: | :--- |
| `0` | All candidate test cases passed assertions. |
| `1` | One or more candidate test cases failed (or errored). |
| `2` | Invalid or missing `elarith.toml` configuration. |

### Using Elarith in GitHub Actions

Gate prompt changes on every pull request:

```yaml
- name: Run prompt regression suite
  env:
    OPENAI_API_KEY: ${{ secrets.OPENAI_API_KEY }}
  run: uvx elarith run --config elarith.toml --export report.md
```

---

## Architecture

```text
src/elarith/
├── cli.py          # Typer CLI entrypoints (`init`, `run`, `--demo`, `--export`)
├── config.py       # Pydantic schema and TOML loader
├── runner.py       # Async parallel execution via LiteLLM, timing, and cost tracking
├── assertions.py   # Deterministic checks (`valid_json`, `contains`, `not_contains`)
├── renderer.py     # Word-level Rich terminal diffs, summary table, and Markdown export
└── demo.py         # Zero-config offline sample suite
```

## Development

Requires **Python 3.11+** and [`uv`](https://docs.astral.sh/uv/).

```bash
git clone [https://github.com/santhoshsharrma/elarith.git](https://github.com/santhoshsharrma/elarith.git)
cd elarith
uv sync
uv run pytest
uv run elarith run --demo
```

## License

MIT