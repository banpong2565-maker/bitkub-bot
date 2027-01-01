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



@pytest.mark.parametrize(
    "order_result,order_info",
    [
        ({"rec": 0.01}, {"error": 0, "result": {
            "status": "filled", "partial_filled": False, "filled": 100,
            "remaining": 0, "history": [{"rate": 10000, "amount": 100}],
        }}),
    ],
)
def test_accepts_only_confirmed_completed_buy(order_result, order_info):
    from execution_safety import is_confirmed_completed_buy
    assert is_confirmed_completed_buy(order_result, order_info)


@pytest.mark.parametrize(
    "order_result,order_info",
    [
        ({"rec": 0.01}, {"error": 0, "result": {
            "status": "unfilled", "partial_filled": False, "filled": 0,
            "remaining": 100, "history": [],
        }}),
        ({"rec": 0.01}, {"error": 0, "result": {
            "status": "filled", "partial_filled": True, "filled": 50,
            "remaining": 50, "history": [{"rate": 10000, "amount": 50}],
        }}),
        ({"rec": 0.01}, {"error": -1, "result": {}}),
        ({"rec": 0}, {"error": 0, "result": {
            "status": "filled", "partial_filled": False, "filled": 100,
            "remaining": 0, "history": [{"rate": 10000, "amount": 100}],
        }}),
        ({"rec": 0.01}, {"error": 0, "result": {
            "status": "filled", "partial_filled": False, "filled": 100,
            "remaining": 0, "history": [],
        }}),
        ({"rec": 0.01}, {"error": 0, "result": {
            "status": "filled", "partial_filled": False, "filled": 100,
            "remaining": 1, "history": [{"rate": 10000, "amount": 100}],
        }}),
    ],
)
def test_rejects_unconfirmed_or_incomplete_buy(order_result, order_info):
    from execution_safety import is_confirmed_completed_buy
    assert not is_confirmed_completed_buy(order_result, order_info)



@pytest.mark.parametrize("position", [
    {"cost_basis_verified": True, "initial_amount": 1, "cost_thb": 100, "entry_price": 100},
])
def test_accepts_explicit_verified_cost_basis(position):
    from execution_safety import has_verified_cost_basis
    assert has_verified_cost_basis(position)


@pytest.mark.parametrize("position", [
    None,
    {},
    {"cost_basis_verified": False, "initial_amount": 1, "cost_thb": 100, "entry_price": 100},
    {"cost_basis_verified": None, "initial_amount": 1, "cost_thb": 100, "entry_price": 100},
    {"cost_basis_verified": True, "initial_amount": 0, "cost_thb": 100, "entry_price": 100},
    {"cost_basis_verified": True, "initial_amount": 1, "cost_thb": -1, "entry_price": 100},
    {"cost_basis_verified": True, "initial_amount": float("nan"), "cost_thb": 100, "entry_price": 100},
])
def test_rejects_unverified_cost_basis(position):
    from execution_safety import has_verified_cost_basis
    assert not has_verified_cost_basis(position)
