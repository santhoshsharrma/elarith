<div align="center">

# Elarith

**`git diff` for LLM prompts.**
Compare outputs, latency, and cost side by side in your terminal, and fail CI when a prompt change regresses.

[![PyPI](https://img.shields.io/pypi/v/elarith.svg)](https://pypi.org/project/elarith/)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![CI](https://github.com/santhoshsharrma/elarith/actions/workflows/ci.yml/badge.svg)](https://github.com/santhoshsharrma/elarith/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](https://github.com/santhoshsharrma/elarith/blob/main/LICENSE)

<img src="https://raw.githubusercontent.com/santhoshsharrma/elarith/main/assets/demo.png" alt="Elarith side-by-side terminal diff" width="900">

</div>

---

## Try it in 5 seconds

No install, no API keys:

```bash
uvx elarith run --demo
```

The demo runs a bundled sample suite through the real assertion, diff, and export pipeline. The baseline fails (it promises a "guaranteed" refund and replies in plain text instead of JSON); the candidate passes.

```text
Case            Baseline                         Candidate   Latency Δ   Cost Δ
refund_policy   FAIL (not_contains:guaranteed)   PASS        -210 ms     -$0.000230
billing_error   FAIL (valid_json)                PASS        -145 ms     -$0.000180
```

## Why Elarith

Edit a system prompt or swap a model and things break quietly: JSON formatting drifts, latency doubles, an answer starts promising things it shouldn't. Pasting into a chat UI and eyeballing it doesn't catch that.

Elarith runs the same test cases against a **baseline** and a **candidate** in parallel, using any provider supported by [LiteLLM](https://docs.litellm.ai/) (OpenAI, Anthropic, Gemini, Ollama, and more). You get:

- **Word-level output diffs**, side by side
- **Deterministic assertions** on every output (no LLM-as-judge, so results are reproducible and free)
- **Inline failure reasons**: `FAIL (not_contains:guaranteed)` tells you exactly which rule broke, and API/runtime problems show as `ERROR`, not `FAIL`
- **Latency and cost deltas** per case
- **A non-zero exit code** when the candidate fails, so CI can block the merge
- **A Markdown report** you can paste into a PR

## Install

```bash
# recommended
uv tool install elarith

# or
pip install elarith

# or run without installing
uvx elarith --help
```

Requires Python 3.11+. If `elarith` isn't found after `uv tool install`, run `uv tool update-shell` and restart your shell.

## Quickstart

```bash
# 1. Create a starter config
elarith init

# 2. Set your provider key (or use a local Ollama model)
export OPENAI_API_KEY="sk-..."

# 3. Run baseline vs. candidate
elarith run

# 4. Export a Markdown report for a PR
elarith run --export report.md
```

## Configuration

`elarith init` writes an `elarith.toml` like this:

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

| Key | Scope | Required | Default | Description |
| :--- | :--- | :---: | :---: | :--- |
| `concurrency` | top-level | No | `5` | Max concurrent LLM requests. |
| `model` | `[baseline]`, `[candidate]` | Yes | | Any LiteLLM model string, e.g. `openai/gpt-4o`, `gemini/gemini-2.5-flash`, `ollama/llama3.2`. |
| `system` | `[baseline]`, `[candidate]` | No | `""` | System prompt sent before each case. |
| `temperature` | `[baseline]`, `[candidate]` | No | unset | Sampling temperature passed to the provider. |
| `name` | `[[cases]]` | Yes | | Case identifier shown in diffs and the summary. |
| `input` | `[[cases]]` | Yes | | User prompt sent to both baseline and candidate. |
| `assert` | `[[cases]]` | No | `[]` | Assertions evaluated on both outputs. |

### Assertions

| Assertion | Passes when |
| :--- | :--- |
| `valid_json` | the response parses as JSON |
| `json_keys:<k1,k2>` | the response is a JSON object with all the listed top-level keys |
| `contains:<text>` | the response contains `<text>` |
| `not_contains:<text>` | the response does not contain `<text>` |

## CLI

```text
elarith init [PATH]        Create a starter elarith.toml (default: ./elarith.toml)
elarith run [OPTIONS]      Run baseline vs. candidate
  -c, --config PATH        Path to TOML config (default: elarith.toml)
  -e, --export PATH        Write a Markdown report to PATH
  --demo                   Run the offline sample suite (no API keys)
```

### Exit codes

| Code | Meaning |
| :---: | :--- |
| `0` | All candidate cases passed. |
| `1` | At least one candidate case failed an assertion or errored. |
| `2` | Missing or invalid config. |

## Use in CI

Gate prompt changes on every pull request:

```yaml
name: prompt-check
on: [pull_request]

jobs:
  elarith:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: astral-sh/setup-uv@v5
      - name: Run prompt regression suite
        env:
          OPENAI_API_KEY: ${{ secrets.OPENAI_API_KEY }}
        run: uvx elarith run --config elarith.toml --export report.md
      - name: Upload report
        if: always()
        uses: actions/upload-artifact@v4
        with:
          name: elarith-report
          path: report.md
```

## How it works

```text
elarith.toml -> runner (async, parallel, LiteLLM) -> assertions -> renderer (Rich diff + summary) -> Markdown export
```

```text
src/elarith/
├── cli.py          Typer entrypoints: init, run, --demo, --export
├── config.py       Pydantic v2 schema and TOML loader
├── runner.py       Async execution, latency timing, cost tracking
├── assertions.py   valid_json, contains, not_contains
├── renderer.py     Word-level Rich diffs, summary table, Markdown export
└── demo.py         Offline sample suite
```

## Roadmap

- [ ] More assertions: `regex`, max latency, max cost
- [ ] Dataset input from `.jsonl` and `.csv`
- [ ] `--json` output for scripting

Missing something you need? [Open an issue](https://github.com/santhoshsharrma/elarith/issues).

## Development

Requires Python 3.11+ and [`uv`](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/santhoshsharrma/elarith.git
cd elarith
uv sync
uv run pytest
uv run elarith run --demo
```

PRs are welcome. Please include a test with any behavior change.

## License

[MIT](https://github.com/santhoshsharrma/elarith/blob/main/LICENSE)
