import json
import re
from dataclasses import dataclass


@dataclass
class AssertionResult:
    rule: str
    passed: bool
    reason: str = ""


def _strip_code_fences(text: str) -> str:
    cleaned = text.strip()
    match = re.match(r"^```(?:json)?\s*\n(.*?)\n```$", cleaned, re.DOTALL)
    return match.group(1).strip() if match else cleaned


def evaluate_assertions(output: str, rules: list[str]) -> list[AssertionResult]:
    results: list[AssertionResult] = []
    for rule in rules:
        if rule == "valid_json":
            try:
                json.loads(_strip_code_fences(output))
                results.append(AssertionResult(rule=rule, passed=True))
            except json.JSONDecodeError as exc:
                results.append(AssertionResult(rule=rule, passed=False, reason=str(exc)))
        elif rule.startswith("json_keys:"):
            keys = [k.strip() for k in rule.split(":", 1)[1].split(",") if k.strip()]
            try:
                parsed = json.loads(_strip_code_fences(output))
            except json.JSONDecodeError as exc:
                results.append(
                    AssertionResult(rule=rule, passed=False, reason=str(exc))
                )
            else:
                if not isinstance(parsed, dict):
                    results.append(
                        AssertionResult(
                            rule=rule,
                            passed=False,
                            reason="Expected a JSON object",
                        )
                    )
                else:
                    missing = [key for key in keys if key not in parsed]
                    results.append(
                        AssertionResult(
                            rule=rule,
                            passed=not missing,
                            reason=(
                                ""
                                if not missing
                                else f"Missing keys: {', '.join(missing)}"
                            ),
                        )
                    )
        elif rule.startswith("contains:"):
            needle = rule.split(":", 1)[1]
            passed = needle.lower() in output.lower()
            results.append(
                AssertionResult(
                    rule=rule,
                    passed=passed,
                    reason="" if passed else f"Missing '{needle}'",
                )
            )
        elif rule.startswith("not_contains:"):
            needle = rule.split(":", 1)[1]
            passed = needle.lower() not in output.lower()
            results.append(
                AssertionResult(
                    rule=rule,
                    passed=passed,
                    reason="" if passed else f"Found forbidden '{needle}'",
                )
            )
        else:
            results.append(
                AssertionResult(rule=rule, passed=False, reason="Unknown assertion rule")
            )
    return results
