from __future__ import annotations

from decimal import Decimal, ROUND_DOWN

from .models import Quote


def amount_to_yocto(value: str | float | Decimal, decimals: int = 24) -> int:
    """Convert a human token amount to the integer amount used by NEP-141."""
    amount = Decimal(str(value))
    if amount < 0:
        raise ValueError("amount cannot be negative")
    scaled = amount * (Decimal(10) ** decimals)
    return int(scaled.to_integral_value(rounding=ROUND_DOWN))


def yocto_to_amount(value: int | str, decimals: int = 24) -> Decimal:
    """Convert an integer NEP-141 amount into a Decimal display amount."""
    raw = Decimal(int(value))
    return raw / (Decimal(10) ** decimals)


def estimate_swap(amount_in: int, reserve_in: int, reserve_out: int, fee_bps: int = 30) -> Quote:
    """Estimate a constant-product AMM swap output.

    Ref has several pool types. This helper intentionally implements the common
    x*y=k path and is safe for local quote previews/tests. Callers can still use
    live Ref RPC/API responses for authoritative execution.
    """
    if amount_in <= 0:
        raise ValueError("amount_in must be positive")
    if reserve_in <= 0 or reserve_out <= 0:
        raise ValueError("reserves must be positive")
    if fee_bps < 0 or fee_bps >= 10_000:
        raise ValueError("fee_bps must be in [0, 10000)")

    amount_after_fee = amount_in * (10_000 - fee_bps) // 10_000
    numerator = amount_after_fee * reserve_out
    denominator = reserve_in + amount_after_fee
    amount_out = numerator // denominator
    no_slippage_out = amount_after_fee * reserve_out // reserve_in
    impact = price_impact_bps(no_slippage_out, amount_out)
    return Quote(
        amount_in=amount_in,
        amount_out=amount_out,
        fee_paid=amount_in - amount_after_fee,
        price_impact_bps=impact,
    )


def price_impact_bps(expected_out: int, quoted_out: int) -> int:
    if expected_out <= 0:
        return 0
    loss = max(expected_out - quoted_out, 0)
    return loss * 10_000 // expected_out
