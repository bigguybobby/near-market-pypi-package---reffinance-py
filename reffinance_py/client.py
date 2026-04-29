from __future__ import annotations

import asyncio
import json
import urllib.parse
import urllib.request
from types import TracebackType
from typing import Any, Self

from .math import estimate_swap
from .models import Pool, Quote, SwapAction, Token

DEFAULT_INDEXER = "https://api.ref.finance"
REF_CONTRACT_ID = "v2.ref-finance.near"


class RefFinanceClient:
    """Small async-capable client for Ref Finance public APIs."""

    def __init__(self, base_url: str = DEFAULT_INDEXER, ref_contract_id: str = REF_CONTRACT_ID, timeout: float = 20.0):
        self.base_url = base_url.rstrip("/")
        self.ref_contract_id = ref_contract_id
        self.timeout = timeout

    async def __aenter__(self) -> Self:
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        return None

    def _get_json_sync(self, path: str, params: dict[str, Any] | None = None) -> Any:
        query = "" if not params else "?" + urllib.parse.urlencode(params)
        req = urllib.request.Request(
            f"{self.base_url}{path}{query}",
            headers={"user-agent": "reffinance-py/0.1"},
        )
        with urllib.request.urlopen(req, timeout=self.timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))

    async def _get_json(self, path: str, params: dict[str, Any] | None = None) -> Any:
        return await asyncio.to_thread(self._get_json_sync, path, params)

    async def get_pools(self, limit: int = 100, offset: int = 0) -> list[Pool]:
        payload = await self._get_json("/list-pools", {"limit": limit, "offset": offset})
        rows = payload if isinstance(payload, list) else payload.get("list", [])
        return [Pool.from_api(row) for row in rows]

    async def get_whitelisted_tokens(self) -> dict[str, Token]:
        payload = await self._get_json("/list-token")
        rows = payload if isinstance(payload, dict) else {str(i): row for i, row in enumerate(payload)}
        return {account_id: Token.from_api(account_id, data) for account_id, data in rows.items()}

    def quote_pool(self, pool: Pool, token_in: str, token_out: str, amount_in: int, fee_bps: int | None = None) -> Quote:
        reserve_in, reserve_out = pool.reserves_for(token_in, token_out)
        return estimate_swap(amount_in, reserve_in, reserve_out, pool.total_fee_bps if fee_bps is None else fee_bps)

    def build_swap_action(
        self,
        pool: Pool,
        token_in: str,
        token_out: str,
        amount_in: int,
        slippage_bps: int = 50,
    ) -> SwapAction:
        quote = self.quote_pool(pool, token_in, token_out, amount_in)
        return SwapAction(
            pool_id=pool.pool_id,
            token_in=token_in,
            token_out=token_out,
            amount_in=amount_in,
            min_amount_out=quote.minimum_out(slippage_bps),
        )

    def build_ft_transfer_call(self, receiver_id: str, amount: int, msg: dict[str, Any]) -> dict[str, Any]:
        """Build args for NEP-141 `ft_transfer_call` into Ref Finance."""
        return {
            "receiver_id": receiver_id,
            "amount": str(amount),
            "msg": json.dumps(msg, separators=(",", ":"), sort_keys=True),
        }
