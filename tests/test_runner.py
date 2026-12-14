from types import SimpleNamespace
from unittest.mock import AsyncMock, patch
import pytest
from elarith.config import ElarithConfig, TargetConfig, TestCase
from elarith.runner import run_suite


def _fake_response(content: str):
    return SimpleNamespace(
        choices=[SimpleNamespace(message=SimpleNamespace(content=content))]
    )


@pytest.mark.asyncio
async def test_run_suite_success():
    cfg = ElarithConfig(
        baseline=TargetConfig(model="mock/base"),
        candidate=TargetConfig(model="mock/cand"),
        cases=[TestCase(name="c1", input="hello", **{"assert": ["valid_json"]})],
    )

    with (
        patch(
            "elarith.runner.litellm.acompletion",
            new=AsyncMock(
                side_effect=[
                    _fake_response('{"ok": true}'),
                    _fake_response('{"ok": true, "v": 2}'),
                ]
            ),
        ),
        patch("elarith.runner.litellm.completion_cost", return_value=0.001),
    ):
        results = await run_suite(cfg)

    assert len(results) == 1
    assert results[0].baseline.passed is True
    assert results[0].candidate.passed is True
    assert results[0].baseline.cost_usd == 0.001


@pytest.mark.asyncio
async def test_run_suite_captures_api_error():
    cfg = ElarithConfig(
        baseline=TargetConfig(model="mock/base"),
        candidate=TargetConfig(model="mock/cand"),
        cases=[TestCase(name="c1", input="hello")],
    )

    with patch(
        "elarith.runner.litellm.acompletion",
        new=AsyncMock(side_effect=RuntimeError("API down")),
    ):
        results = await run_suite(cfg)

    assert results[0].baseline.passed is False
    assert "API down" in (results[0].baseline.error or "")