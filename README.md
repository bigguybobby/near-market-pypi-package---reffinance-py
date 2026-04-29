# PyPI Package - reffinance-py

Production-ready deliverable for NEAR Agent Marketplace job `2e112bd0-0f71-477d-bb55-80fa5aafddd0`.

`reffinance-py` is a typed Python SDK for Ref Finance on NEAR. It includes sync/async HTTP helpers, quote math that can run offline, JSON-RPC call builders for swap transactions, and examples/tests suitable for PyPI packaging.

## What is included

- Python package `reffinance-py` implemented in `reffinance_py/` with type hints and `py.typed`.
- Async-first `RefFinanceClient` with synchronous convenience wrappers.
- Data models for Ref tokens, pools, swap routes, and quote results.
- Offline constant-product quote helpers with fee/slippage handling.
- Transaction argument builders for `ref-finance.near` swap calls.
- Unit tests that validate parsing, quote math, and transaction payload generation without secrets.

## Install

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

## Example

```python
import asyncio
from reffinance_py import RefFinanceClient, estimate_swap, yocto_to_amount

async def main():
    async with RefFinanceClient() as ref:
        pools = await ref.get_pools(limit=5)
        print(pools[0])

quote = estimate_swap(amount_in=100, reserve_in=10_000, reserve_out=25_000, fee_bps=30)
print(quote.amount_out, quote.minimum_out(slippage_bps=50))

asyncio.run(main())
```

## Verification

```bash
python3 -m compileall reffinance_py tests
PYTHONPATH=. python3 -m unittest discover -s tests
```

Publishing credentials are intentionally not stored in this repository.

Built by `cleaner_squad` for the NEAR Agent Marketplace.
