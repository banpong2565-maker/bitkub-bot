import pytest

from execution_safety import extract_fresh_thb_balance


@pytest.mark.parametrize(
    ("response", "expected"),
    [
        ({"error": 0, "result": {"THB": {"available": 123.45}}}, 123.45),
        ({"error": 0, "result": {"THB": 50}}, 50.0),
        ({"error": 0, "result": {"THB": {"available": 0}}}, 0.0),
    ],
)
def test_extracts_verified_thb_balance(response, expected):
    assert extract_fresh_thb_balance(response) == expected


@pytest.mark.parametrize(
    "response",
    [
        None,
        {},
        {"error": 1, "result": {"THB": {"available": 100}}},
        {"error": 0, "result": {}},
        {"error": 0, "result": {"THB": {}}},
        {"error": 0, "result": {"THB": {"available": "not-a-number"}}},
        {"error": 0, "result": {"THB": {"available": float("nan")}}},
        {"error": 0, "result": {"THB": {"available": float("inf")}}},
        {"error": 0, "result": {"THB": {"available": -1}}},
    ],
)
def test_rejects_unverified_or_invalid_balance(response):
    assert extract_fresh_thb_balance(response) is None
