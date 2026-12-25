import unittest

import numpy as np

from geothermal_reservoir_simulator.scenarios import get_scenario
from geothermal_reservoir_simulator.simulation import simulate


class TestSimulation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.baseline = simulate(get_scenario("baseline"))

    def test_output_shapes(self):
        result = self.baseline
        self.assertEqual(len(result.time_years), 30 * 12 + 1)
        for attr in ("pressure_mpa", "temperature_c", "power_mw", "production_kg_s"):
            self.assertEqual(len(getattr(result, attr)), len(result.time_years))

    def test_initial_state(self):
        self.assertAlmostEqual(self.baseline.pressure_mpa[0], 12.0)
        self.assertAlmostEqual(self.baseline.temperature_c[0], 240.0)
        self.assertAlmostEqual(self.baseline.production_kg_s[0], 250.0)

    def test_pressure_and_temperature_decline(self):
        self.assertLess(self.baseline.pressure_mpa[-1], 12.0)
        self.assertLess(self.baseline.temperature_c[-1], 240.0)
        self.assertLess(self.baseline.power_mw[-1], self.baseline.power_mw[0])

    def test_all_values_finite_and_positive(self):
        for attr in ("pressure_mpa", "temperature_c", "power_mw"):
            values = getattr(self.baseline, attr)
            self.assertTrue(np.all(np.isfinite(values)))
            self.assertTrue(np.all(values > 0))

    def test_cumulative_quantities_grow(self):
        self.assertTrue(np.all(np.diff(self.baseline.cumulative_produced_kg) >= 0))
        self.assertGreater(self.baseline.cumulative_energy_mwh[-1], 0)

    def test_reinjection_is_fraction_of_production(self):
        ratio = self.baseline.reinjection_kg_s / self.baseline.production_kg_s
        np.testing.assert_allclose(ratio, 0.75, rtol=1e-9)

    def test_shorter_horizon(self):
        cfg = get_scenario("baseline")
        cfg.years = 5.0
        result = simulate(cfg)
        self.assertAlmostEqual(result.time_years[-1], 5.0)

    def test_finer_steps_agree(self):
        coarse = self.baseline.summary()
        fine = simulate(get_scenario("baseline"), steps_per_year=52).summary()
        self.assertAlmostEqual(coarse["final_pressure_mpa"],
                               fine["final_pressure_mpa"], places=2)
        self.assertAlmostEqual(coarse["final_temperature_c"],
                               fine["final_temperature_c"], places=1)

    def test_summary_keys(self):
        summary = self.baseline.summary()
        for key in ("initial_power_mw", "final_power_mw", "final_pressure_mpa",
                    "final_temperature_c", "gross_energy_gwh"):
            self.assertIn(key, summary)


if __name__ == "__main__":
    unittest.main()
