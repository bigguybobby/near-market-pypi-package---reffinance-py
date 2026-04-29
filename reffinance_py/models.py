from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Any


@dataclass(frozen=True, slots=True)
class Token:
    """Ref/NEAR fungible-token metadata."""

    account_id: str
    symbol: str
    decimals: int = 24
    icon: str | None = None

    @classmethod
    def from_api(cls, account_id: str, payload: dict[str, Any]) -> "Token":
        return cls(
            account_id=account_id,
            symbol=str(payload.get("symbol") or account_id),
            decimals=int(payload.get("decimals") or 24),
            icon=payload.get("icon"),
        )


@dataclass(frozen=True, slots=True)
class Pool:
    """Ref Finance pool snapshot."""

    pool_id: int
    token_account_ids: tuple[str, ...]
    amounts: tuple[int, ...]
    total_fee_bps: int = 30
    shares_total_supply: int | None = None

    @classmethod
    def from_api(cls, payload: dict[str, Any]) -> "Pool":
        return cls(
            pool_id=int(payload.get("id") or payload.get("pool_id") or 0),
            token_account_ids=tuple(str(v) for v in payload.get("token_account_ids", [])),
            amounts=tuple(int(v) for v in payload.get("amounts", [])),
            total_fee_bps=int(payload.get("total_fee") or payload.get("total_fee_bps") or 30),
            shares_total_supply=(
                int(payload["shares_total_supply"])
                if payload.get("shares_total_supply") is not None
                else None
            ),
        )

    def reserves_for(self, token_in: str, token_out: str) -> tuple[int, int]:
        try:
            idx_in = self.token_account_ids.index(token_in)
            idx_out = self.token_account_ids.index(token_out)
        except ValueError as exc:
            raise ValueError("token pair is not present in this pool") from exc
        return self.amounts[idx_in], self.amounts[idx_out]


@dataclass(frozen=True, slots=True)
class Quote:
    amount_in: int
    amount_out: int
    fee_paid: int
    price_impact_bps: int

    def minimum_out(self, slippage_bps: int = 50) -> int:
        if slippage_bps < 0 or slippage_bps > 10_000:
            raise ValueError("slippage_bps must be between 0 and 10000")
        return self.amount_out * (10_000 - slippage_bps) // 10_000

    def as_decimal(self, decimals: int) -> Decimal:
        return Decimal(self.amount_out) / (Decimal(10) ** decimals)


@dataclass(frozen=True, slots=True)
class SwapAction:
    """Serializable Ref `swap` action."""

    pool_id: int
    token_in: str
    token_out: str
    amount_in: int
    min_amount_out: int

    def to_ref_args(self) -> dict[str, Any]:
        return {
            "pool_id": self.pool_id,
            "token_in": self.token_in,
            "token_out": self.token_out,
            "amount_in": str(self.amount_in),
            "min_amount_out": str(self.min_amount_out),
        }
