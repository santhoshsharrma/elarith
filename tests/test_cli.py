from pathlib import Path
from unittest.mock import AsyncMock, patch
from typer.testing import CliRunner
from elarith.cli import app
from elarith.config import TestCase
from elarith.runner import CaseDiffResult, RunOutput

runner = CliRunner()


def test_cli_init_creates_config(tmp_path: Path):
    target = tmp_path / "elarith.toml"
    result = runner.invoke(app, ["init", str(target)])
    assert result.exit_code == 0
    assert target.exists()


def test_cli_run_exits_nonzero_on_candidate_failure(tmp_path: Path):
    cfg_file = tmp_path / "elarith.toml"
    report_file = tmp_path / "report.md"
    cfg_file.write_text(
        """
[baseline]
model = "mock/a"
[candidate]
model = "mock/b"
[[cases]]
name = "t1"
input = "hi"
""",
        encoding="utf-8",
    )

    fake_results = [
        CaseDiffResult(
            case=TestCase(name="t1", input="hi"),
            baseline=RunOutput(text="ok", latency_ms=10.0, cost_usd=0.0, assertions=[]),
            candidate=RunOutput(
                text="", latency_ms=10.0, cost_usd=0.0, assertions=[], error="boom"
            ),
        )
    ]

    with patch("elarith.cli.run_suite", new=AsyncMock(return_value=fake_results)):
        result = runner.invoke(
            app, ["run", "--config", str(cfg_file), "--export", str(report_file)]
        )

    assert result.exit_code == 1
    assert report_file.exists()
    assert "| `t1` | PASS | ERROR |" in report_file.read_text(encoding="utf-8")