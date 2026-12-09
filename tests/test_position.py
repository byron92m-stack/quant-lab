import unittest

from quantlab.risk.position import plan_long


class PositionPlanTest(unittest.TestCase):
    def test_ten_x_stop_is_barely_above_liquidation(self):
        plan = plan_long(
            equity=100_000,
            risk_pct=1.0,
            entry=45_000,
            stop=42_000,
            leverage=10,
            take_profit=50_000,
        )
        self.assertAlmostEqual(plan.risk_amount, 1_000.0, places=6)
        self.assertAlmostEqual(plan.size_units, 1 / 3, places=6)
        self.assertAlmostEqual(plan.notional, 15_000.0, places=6)
        self.assertAlmostEqual(plan.margin, 1_500.0, places=6)
        self.assertAlmostEqual(plan.liquidation_price, 40_725.0, places=6)
        self.assertTrue(plan.stop_executable)
        self.assertAlmostEqual(plan.liquidation_buffer_pct, 2.833333, places=4)
        self.assertAlmostEqual(plan.r_multiple, 5_000 / 3_000, places=6)
        self.assertTrue(any("3x" in w for w in plan.warnings))

    def test_three_x_wide_stop_survives_the_wick(self):
        plan = plan_long(
            equity=100_000,
            risk_pct=1.0,
            entry=45_000,
            stop=40_000,
            leverage=3,
            take_profit=50_000,
        )
        self.assertAlmostEqual(plan.size_units, 0.2, places=6)
        self.assertAlmostEqual(plan.notional, 9_000.0, places=6)
        self.assertAlmostEqual(plan.margin, 3_000.0, places=6)
        self.assertAlmostEqual(plan.liquidation_price, 30_225.0, places=6)
        self.assertTrue(plan.stop_executable)
        self.assertAlmostEqual(plan.r_multiple, 1.0, places=6)
        self.assertEqual(plan.warnings, ())

    def test_pending_40k_order_has_stop_below_liquidation(self):
        plan = plan_long(
            equity=100_000,
            risk_pct=1.0,
            entry=40_000,
            stop=36_000,
            leverage=10,
            take_profit=50_000,
        )
        self.assertAlmostEqual(plan.size_units, 0.25, places=6)
        self.assertAlmostEqual(plan.margin, 1_000.0, places=6)
        self.assertAlmostEqual(plan.liquidation_price, 36_200.0, places=6)
        self.assertFalse(plan.stop_executable)
        self.assertLess(plan.liquidation_buffer_pct, 0)
        self.assertTrue(any("liquidat" in w for w in plan.warnings))

    def test_spot_has_no_leverage_warning(self):
        plan = plan_long(
            equity=100_000,
            risk_pct=1.0,
            entry=45_000,
            stop=40_000,
            leverage=1,
        )
        self.assertTrue(plan.stop_executable)
        self.assertAlmostEqual(plan.margin, 9_000.0, places=6)
        self.assertFalse(any("3x" in w for w in plan.warnings))

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            plan_long(equity=100_000, risk_pct=1, entry=45_000, stop=45_000)
        with self.assertRaises(ValueError):
            plan_long(equity=100_000, risk_pct=1, entry=45_000, stop=40_000, leverage=0.5)
        with self.assertRaises(ValueError):
            plan_long(
                equity=100_000,
                risk_pct=1,
                entry=45_000,
                stop=40_000,
                take_profit=44_000,
            )


if __name__ == "__main__":
    unittest.main()
