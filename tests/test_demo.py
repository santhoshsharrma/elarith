from pathlib import Path
from typer.testing import CliRunner
from elarith.cli import app
from elarith.demo import build_demo_suite

runner = CliRunner()


def test_demo_suite_assertions() -> None:
    suite = build_demo_suite()
    by_name = {r.case.name: r for r in suite.results}

    assert not by_name["refund_policy"].baseline.passed
    assert by_name["refund_policy"].candidate.passed

    assert not by_name["billing_error"].baseline.passed
    assert by_name["billing_error"].candidate.passed


def test_run_demo_and_export(tmp_path: Path) -> None:
    report_path = tmp_path / "demo_report.md"
    result = runner.invoke(app, ["run", "--demo", "--export", str(report_path)])

    assert result.exit_code == 0
    assert "refund_policy" in result.stdout
    assert "billing_error" in result.stdout
    assert "FAIL" in result.stdout
    assert "PASS" in result.stdout
    assert report_path.exists()

    content = report_path.read_text(encoding="utf-8")
    assert "# Elarith Diff Report" in content
    assert "-$0.000230" in content
    assert "FAIL (" in content