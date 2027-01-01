"""Fail-closed validation helpers for live order preconditions."""

import math
from typing import Any, Optional


def extract_fresh_thb_balance(response: Any) -> Optional[float]:
    """Return verified available THB, or None when the API response is unusable.

    A missing/failed response must never be interpreted as a zero balance or
    replaced with a stale balance from an earlier market scan.
    """
    if not isinstance(response, dict) or response.get("error") != 0:
        return None

    result = response.get("result")
    if not isinstance(result, dict) or "THB" not in result:
        return None

    thb = result["THB"]
    if isinstance(thb, dict):
        value = thb.get("available")
    else:
        value = thb

    try:
        balance = float(value)
    except (TypeError, ValueError):
        return None

    if not math.isfinite(balance) or balance < 0:
        return None
    return balance



def is_confirmed_completed_buy(order_result: Any, order_info_response: Any) -> bool:
    """Accept BUY accounting only when Bitkub confirms a fully matched order.

    An order acknowledgement is not proof of a fill. Partial, open, cancelled,
    unknown, or incomplete responses must not create a verified cost basis.
    """
    if not isinstance(order_result, dict) or not isinstance(order_info_response, dict):
        return False
    if order_info_response.get("error") != 0:
        return False

    info = order_info_response.get("result")
    if not isinstance(info, dict) or str(info.get("status", "")).lower() != "filled":
        return False
    if info.get("partial_filled") is not False:
        return False

    try:
        filled = float(info.get("filled"))
        remaining = float(info.get("remaining"))
        received = float(order_result.get("rec"))
    except (TypeError, ValueError):
        return False

    if not all(math.isfinite(x) for x in (filled, remaining, received)):
        return False
    if filled <= 0 or remaining != 0 or received <= 0:
        return False

    history = info.get("history")
    if not isinstance(history, list) or not history:
        return False
    valid_fills = 0
    for fill in history:
        if not isinstance(fill, dict):
            continue
        try:
            rate = float(fill.get("rate"))
            amount = float(fill.get("amount"))
        except (TypeError, ValueError):
            continue
        if math.isfinite(rate) and math.isfinite(amount) and rate > 0 and amount > 0:
            valid_fills += 1
    return valid_fills > 0



def has_verified_cost_basis(position: Any) -> bool:
    """True only for a position with an explicitly verified, positive cost basis."""
    if not isinstance(position, dict) or position.get("cost_basis_verified") is not True:
        return False
    try:
        amount = float(position.get("initial_amount"))
        cost = float(position.get("cost_thb"))
        entry_price = float(position.get("entry_price"))
    except (TypeError, ValueError):
        return False
    return all(math.isfinite(x) and x > 0 for x in (amount, cost, entry_price))
