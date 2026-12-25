import math
import unittest

from geothermal_reservoir_simulator.decline import (
    arps_cumulative,
    arps_rate,
    instantaneous_decline,
)


class TestArpsDecline(unittest.TestCase):
    def test_initial_rate_at_zero_time(self):
        for b in (0.0, 0.4, 1.0):
            self.assertAlmostEqual(arps_rate(100.0, 0.05, b, 0.0), 100.0)

    def test_exponential_matches_formula(self):
        for t in (1.0, 5.0, 20.0):
            self.assertAlmostEqual(arps_rate(100.0, 0.05, 0.0, t),
                                   100.0 * math.exp(-0.05 * t))

    def test_harmonic_matches_formula(self):
        self.assertAlmostEqual(arps_rate(100.0, 0.05, 1.0, 10.0), 100.0 / 1.5)

    def test_rate_decreases_monotonically(self):
        rates = [arps_rate(100.0, 0.05, 0.4, t) for t in range(0, 31, 5)]
        self.assertEqual(rates, sorted(rates, reverse=True))

    def test_higher_b_declines_slower_late(self):
        self.assertGreater(arps_rate(100.0, 0.05, 1.0, 20.0),
                           arps_rate(100.0, 0.05, 0.0, 20.0))

    def test_zero_decline_is_constant(self):
        self.assertEqual(arps_rate(100.0, 0.0, 0.4, 30.0), 100.0)
        self.assertEqual(arps_cumulative(100.0, 0.0, 0.4, 30.0), 3000.0)

    def test_cumulative_matches_numeric_integral(self):
        qi, di, b, years = 100.0, 0.05, 0.4, 10.0
        steps = 20000
        numeric = sum(arps_rate(qi, di, b, (i + 0.5) * years / steps)
                      for i in range(steps)) * years / steps
        self.assertAlmostEqual(arps_cumulative(qi, di, b, years), numeric, places=3)

    def test_cumulative_harmonic(self):
        self.assertAlmostEqual(arps_cumulative(100.0, 0.05, 1.0, 10.0),
                               100.0 / 0.05 * math.log1p(0.5))

    def test_instantaneous_decline_falls_for_hyperbolic(self):
        self.assertAlmostEqual(instantaneous_decline(0.05, 0.4, 0.0), 0.05)
        self.assertLess(instantaneous_decline(0.05, 0.4, 10.0), 0.05)
        self.assertAlmostEqual(instantaneous_decline(0.05, 0.0, 10.0), 0.05)


if __name__ == "__main__":
    unittest.main()
