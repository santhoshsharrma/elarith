import asyncio
from dataclasses import dataclass
import time
import litellm
from elarith.assertions import AssertionResult, evaluate_assertions
from elarith.config import ElarithConfig, TargetConfig, TestCase

litellm.suppress_debug_info = True


@dataclass
class RunOutput:
    text: str
    latency_ms: float
    cost_usd: float
    assertions: list[AssertionResult]
    error: str | None = None

    @property
    def passed(self) -> bool:
        return self.error is None and all(a.passed for a in self.assertions)


@dataclass
class CaseDiffResult:
    case: TestCase
    baseline: RunOutput
    candidate: RunOutput


async def _call_target(
    target: TargetConfig,
    case: TestCase,
    semaphore: asyncio.Semaphore,
) -> RunOutput:
    messages = []
    if target.system:
        messages.append({"role": "system", "content": target.system})
    messages.append({"role": "user", "content": case.input})

    async with semaphore:
        start = time.perf_counter()
        try:
            kwargs: dict = {"model": target.model, "messages": messages}
            if target.temperature is not None:
                kwargs["temperature"] = target.temperature
            response = await litellm.acompletion(**kwargs)
            
        
            latency_ms = (time.perf_counter() - start) * 1000
            text = response.choices[0].message.content or ""
            try:
                cost_usd = float(litellm.completion_cost(completion_response=response))
            except Exception:
                cost_usd = 0.0
            assertions = evaluate_assertions(text, case.assertions)
            return RunOutput(
                text=text,
                latency_ms=latency_ms,
                cost_usd=cost_usd,
                assertions=assertions,
            )
        except Exception as exc:
            latency_ms = (time.perf_counter() - start) * 1000
            return RunOutput(
                text="",
                latency_ms=latency_ms,
                cost_usd=0.0,
                assertions=[],
                error=str(exc),
            )


async def run_suite(config: ElarithConfig) -> list[CaseDiffResult]:
    semaphore = asyncio.Semaphore(config.concurrency)

    async def _run_case(case: TestCase) -> CaseDiffResult:
        base_out, cand_out = await asyncio.gather(
            _call_target(config.baseline, case, semaphore),
            _call_target(config.candidate, case, semaphore),
        )
        return CaseDiffResult(case=case, baseline=base_out, candidate=cand_out)

    return await asyncio.gather(*(_run_case(c) for c in config.cases))