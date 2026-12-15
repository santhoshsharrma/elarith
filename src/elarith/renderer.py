import difflib
from pathlib import Path
from rich.console import Console
from rich.table import Table
from rich.text import Text
from elarith.runner import CaseDiffResult, RunOutput

console = Console()


def _build_diff_texts(base: str, cand: str) -> tuple[Text, Text]:
    base_words = base.split()
    cand_words = cand.split()
    matcher = difflib.SequenceMatcher(None, base_words, cand_words)

    left = Text()
    right = Text()
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        b_seg = " ".join(base_words[i1:i2])
        c_seg = " ".join(cand_words[j1:j2])
        if tag == "equal":
            left.append(b_seg + " ")
            right.append(c_seg + " ")
        elif tag == "replace":
            left.append(b_seg + " ", style="bold red on #3b1219")
            right.append(c_seg + " ", style="bold green on #123b1c")
        elif tag == "delete":
            left.append(b_seg + " ", style="bold red on #3b1219")
        elif tag == "insert":
            right.append(c_seg + " ", style="bold green on #123b1c")
    return left, right


def _format_cost_delta(delta: float) -> str:
    sign = "-" if delta < 0 else "+"
    return f"{sign}${abs(delta):.6f}"


def _format_status(output: RunOutput, *, rich: bool) -> str:
    if output.error:
        return "[red]FAIL[/red] [dim](error)[/dim]" if rich else "ERROR"
    if output.passed:
        return "[green]PASS[/green]" if rich else "PASS"

    failed = [
        getattr(a, "rule", None)
        or getattr(a, "name", None)
        or getattr(a, "assertion", None)
        or str(a)
        for a in output.assertions
        if not a.passed
    ]
    reasons = ", ".join(failed)
    if rich:
        return f"[red]FAIL[/red] [dim]({reasons})[/dim]" if reasons else "[red]FAIL[/red]"
    return f"FAIL ({reasons})" if reasons else "FAIL"


def render_results(results: list[CaseDiffResult], base_model: str, cand_model: str) -> None:
    for res in results:
        diff_table = Table(
            title=f"[bold]Case:[/bold] {res.case.name}",
            show_header=True,
            expand=True,
            border_style="dim",
        )
        diff_table.add_column(f"Baseline ({base_model})", ratio=1)
        diff_table.add_column(f"Candidate ({cand_model})", ratio=1)

        if res.baseline.error or res.candidate.error:
            left_text = Text(res.baseline.error or res.baseline.text, style="red" if res.baseline.error else "")
            right_text = Text(res.candidate.error or res.candidate.text, style="red" if res.candidate.error else "")
        else:
            left_text, right_text = _build_diff_texts(res.baseline.text, res.candidate.text)

        diff_table.add_row(left_text, right_text)
        console.print(diff_table)

    summary = Table(title="[bold]Summary[/bold]", show_header=True, expand=True)
    summary.add_column("Case")
    summary.add_column("Baseline")
    summary.add_column("Candidate")
    summary.add_column("Latency Δ", justify="right")
    summary.add_column("Cost Δ", justify="right")

    for res in results:
        b_status = _format_status(res.baseline, rich=True)
        c_status = _format_status(res.candidate, rich=True)
        lat_delta = res.candidate.latency_ms - res.baseline.latency_ms
        cost_delta = res.candidate.cost_usd - res.baseline.cost_usd
        lat_color = "green" if lat_delta <= 0 else "yellow"
        cost_color = "green" if cost_delta <= 0 else "yellow"

        summary.add_row(
            res.case.name,
            b_status,
            c_status,
            f"[{lat_color}]{lat_delta:+.0f} ms[/{lat_color}]",
            f"[{cost_color}]{_format_cost_delta(cost_delta)}[/{cost_color}]",
        )

    console.print(summary)


def export_markdown(results: list[CaseDiffResult], path: Path) -> None:
    lines = [
        "# Elarith Diff Report\n",
        "| Case | Baseline | Candidate | Latency Δ | Cost Δ |",
        "| :--- | :---: | :---: | :---: | :---: |",
    ]
    for res in results:
        b = _format_status(res.baseline, rich=False)
        c = _format_status(res.candidate, rich=False)
        lat = f"{res.candidate.latency_ms - res.baseline.latency_ms:+.0f} ms"
        cost = _format_cost_delta(res.candidate.cost_usd - res.baseline.cost_usd)
        lines.append(f"| `{res.case.name}` | {b} | {c} | {lat} | {cost} |")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")