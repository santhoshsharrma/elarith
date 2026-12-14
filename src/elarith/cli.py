import asyncio
from pathlib import Path
import typer
from rich.console import Console
from elarith.config import load_config
from elarith.renderer import export_markdown, render_results
from elarith.runner import run_suite

app = typer.Typer(help="git diff for LLM prompts — compare outputs, latency, and cost.")
console = Console()

SAMPLE_CONFIG = """[baseline]
model = "openai/gpt-4o-mini"
system = "You are a concise support agent. Reply in valid JSON."

[candidate]
model = "openai/gpt-4o"
system = "You are a concise support agent. Reply in valid JSON with keys: answer, confidence."

[[cases]]
name = "refund_policy"
input = "Can I get a refund after 45 days?"
assert = ["valid_json", "not_contains:guaranteed"]

[[cases]]
name = "billing_error"
input = "I was charged twice this month."
assert = ["valid_json"]
"""


@app.command()
def init(
    path: Path = typer.Argument(Path("elarith.toml"), help="Path to create the config file"),
) -> None:
    """Create a starter elarith.toml configuration file."""
    if path.exists():
        console.print(f"[yellow]{path} already exists.[/yellow]")
        raise typer.Exit(code=1)
    path.write_text(SAMPLE_CONFIG, encoding="utf-8")
    console.print(f"[green]Created {path}[/green] — set your API key and run `elarith run`.")


@app.command()
def run(
    config: Path = typer.Option(Path("elarith.toml"), "--config", "-c", help="Path to config file"),
    export: Path | None = typer.Option(None, "--export", "-e", help="Export Markdown report"),
) -> None:
    """Run baseline vs. candidate prompts and display side-by-side diffs."""
    try:
        cfg = load_config(config)
    except Exception as exc:
        console.print(f"[red]Config error:[/red] {exc}")
        raise typer.Exit(code=2)

    with console.status("[bold cyan]Running prompts in parallel...[/bold cyan]"):
        results = asyncio.run(run_suite(cfg))

    render_results(results, cfg.baseline.model, cfg.candidate.model)

    if export:
        export_markdown(results, export)
        console.print(f"[dim]Report exported to {export}[/dim]")

    if any(not r.candidate.passed for r in results):
        raise typer.Exit(code=1)