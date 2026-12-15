from elarith.assertions import evaluate_assertions


def test_valid_json_plain_and_fenced():
    plain = '{"answer": "yes", "confidence": 0.9}'
    fenced = '```json\n{"answer": "yes"}\n```'

    assert evaluate_assertions(plain, ["valid_json"])[0].passed is True
    assert evaluate_assertions(fenced, ["valid_json"])[0].passed is True


def test_invalid_json_fails():
    res = evaluate_assertions("not json at all", ["valid_json"])[0]
    assert res.passed is False
    assert res.reason != ""


def test_contains_and_not_contains_case_insensitive():
    text = "We offer a 30-day REFUND window."
    results = evaluate_assertions(
        text,
        ["contains:refund", "not_contains:guaranteed", "not_contains:30-day"],
    )
    assert results[0].passed is True
    assert results[1].passed is True
    assert results[2].passed is False


def test_unknown_rule_fails():
    res = evaluate_assertions("hello", ["regex:^hi$"])[0]
    assert res.passed is False
    assert "Unknown" in res.reason


def test_json_keys_passes_when_all_keys_present():
    res = evaluate_assertions(
        '{"answer": "yes", "confidence": 0.9}', ["json_keys:answer,confidence"]
    )[0]
    assert res.passed is True


def test_json_keys_missing_key_fails():
    res = evaluate_assertions('{"answer": "yes"}', ["json_keys:answer,confidence"])[0]
    assert res.passed is False
    assert "confidence" in res.reason


def test_json_keys_array_fails():
    res = evaluate_assertions('["answer", "confidence"]', ["json_keys:answer,confidence"])[0]
    assert res.passed is False
    assert res.reason != ""


def test_json_keys_invalid_json_fails():
    res = evaluate_assertions("not json at all", ["json_keys:answer,confidence"])[0]
    assert res.passed is False
    assert res.reason != ""
