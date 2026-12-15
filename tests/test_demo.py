from pathlib import Path
from typer.testing import CliRunner
from elarith.cli import app

runner = CliRunner()


def test_run_demo_and_export(tmp_path: Path) -> None:
    report_path = tmp_path / "demo_report.md"
    result = runner.invoke(app, ["run", "--demo", "--export", str(report_path)])

    assert result.exit_code == 0
    assert "refund_policy" in result.stdout
    assert "billing_error" in result.stdout
    assert report_path.exists()
    content = report_path.read_text(encoding="utf-8")
    assert "# Elarith Diff Report" in content