import unittest

from reffinance_py import Pool, RefFinanceClient, amount_to_yocto, estimate_swap, yocto_to_amount


class RefFinancePyTests(unittest.TestCase):
    def test_amount_conversion(self):
        self.assertEqual(amount_to_yocto("1.25", decimals=6), 1_250_000)
        self.assertEqual(yocto_to_amount(1_250_000, decimals=6), yocto_to_amount("1250000", decimals=6))

    def test_estimate_swap(self):
        quote = estimate_swap(amount_in=1_000, reserve_in=100_000, reserve_out=200_000, fee_bps=30)
        self.assertGreater(quote.amount_out, 0)
        self.assertLess(quote.amount_out, 2_000)
        self.assertLessEqual(quote.minimum_out(100), quote.amount_out)

    def test_pool_quote_and_payload(self):
        pool = Pool(pool_id=42, token_account_ids=("wrap.near", "usdt.tether-token.near"), amounts=(10_000, 25_000), total_fee_bps=30)
        client = RefFinanceClient()
        action = client.build_swap_action(pool, "wrap.near", "usdt.tether-token.near", 100, slippage_bps=50)
        args = action.to_ref_args()
        self.assertEqual(args["pool_id"], 42)
        self.assertEqual(args["token_in"], "wrap.near")
        self.assertTrue(args["min_amount_out"].isdigit())


if __name__ == "__main__":
    unittest.main()
