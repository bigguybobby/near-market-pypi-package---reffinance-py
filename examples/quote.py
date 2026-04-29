import asyncio

from reffinance_py import RefFinanceClient, amount_to_yocto


async def main() -> None:
    async with RefFinanceClient() as ref:
        pools = await ref.get_pools(limit=3)
        for pool in pools:
            print(pool)

    # Offline quote example using synthetic reserves.
    amount_in = amount_to_yocto("1")
    print("1 NEAR raw amount:", amount_in)


if __name__ == "__main__":
    asyncio.run(main())
