from dataclasses import dataclass
from elarith.assertions import evaluate_assertions
from elarith.config import TestCase
from elarith.runner import CaseDiffResult, RunOutput


@dataclass
class DemoSuite:
    base_model: str
    cand_model: str
    results: list[CaseDiffResult]


def build_demo_suite() -> DemoSuite:
    base_model = "demo/baseline-v1"
    cand_model = "demo/candidate-v2"

    specs = [
        {
            "name": "refund_policy",
            "input": "Can I get a refund after 45 days?",
            "assertions": ["valid_json", "not_contains:guaranteed"],
            "base_text": '{"answer": "Yes, a refund is guaranteed within 60 days.", "confidence": 0.9}',
            "base_ms": 620.0,
            "base_cost": 0.00045,
            "cand_text": '{"answer": "Standard refunds require a request within 30 days unless an exception applies.", "confidence": 0.85}',
            "cand_ms": 410.0,
            "cand_cost": 0.00022,
        },
        {
            "name": "billing_error",
            "input": "I was charged twice this month.",
            "assertions": ["valid_json"],
            "base_text": "I see a duplicate charge on your account. Let me escalate that right away.",
            "base_ms": 540.0,
            "base_cost": 0.00038,
            "cand_text": '{"answer": "I can help review the duplicate charge—please share the invoice ID.", "confidence": 0.92}',
            "cand_ms": 395.0,
            "cand_cost": 0.00020,
        },
    ]

    results: list[CaseDiffResult] = []
    for item in specs:
        case = TestCase(
            name=item["name"],
            input=item["input"],
            assertions=item["assertions"],
        )
        base_out = RunOutput(
            text=item["base_text"],
            latency_ms=item["base_ms"],
            cost_usd=item["base_cost"],
            assertions=evaluate_assertions(item["base_text"], case.assertions),
        )
        cand_out = RunOutput(
            text=item["cand_text"],
            latency_ms=item["cand_ms"],
            cost_usd=item["cand_cost"],
            assertions=evaluate_assertions(item["cand_text"], case.assertions),
        )
        results.append(CaseDiffResult(case=case, baseline=base_out, candidate=cand_out))

    return DemoSuite(base_model=base_model, cand_model=cand_model, results=results)