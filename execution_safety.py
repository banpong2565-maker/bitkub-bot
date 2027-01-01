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
