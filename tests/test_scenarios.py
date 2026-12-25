import unittest

from geothermal_reservoir_simulator.errors import ConfigError
from geothermal_reservoir_simulator.scenarios import builtin_scenarios, get_scenario
from geothermal_reservoir_simulator.simulation import simulate


class TestScenarios(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.results = {name: simulate(cfg)
                       for name, cfg in builtin_scenarios().items()}

    def test_four_builtin_scenarios(self):
        self.assertEqual(sorted(builtin_scenarios()),
                         ["aggressive-production", "baseline",
                          "high-reinjection", "make-up-wells"])

    def test_unknown_scenario_rejected(self):
        with self.assertRaises(ConfigError):
            get_scenario("does-not-exist")

    def test_high_reinjection_supports_pressure_but_cools_more(self):
        base = self.results["baseline"].summary()
        high = self.results["high-reinjection"].summary()
        self.assertGreater(high["final_pressure_mpa"], base["final_pressure_mpa"])
        self.assertLess(high["final_temperature_c"], base["final_temperature_c"])

    def test_aggressive_draws_down_hardest_and_makes_most_early_power(self):
        base = self.results["baseline"].summary()
        agg = self.results["aggressive-production"].summary()
        self.assertGreater(agg["initial_power_mw"], base["initial_power_mw"])
        self.assertLess(agg["final_pressure_mpa"], base["final_pressure_mpa"])

    def test_makeup_wells_sustain_power(self):
        base = self.results["baseline"].summary()
        makeup = self.results["make-up-wells"].summary()
        self.assertGreater(makeup["final_power_mw"], base["final_power_mw"])
        self.assertGreater(makeup["gross_energy_gwh"], base["gross_energy_gwh"])

    def test_scenarios_share_initial_state(self):
        for result in self.results.values():
            self.assertAlmostEqual(result.pressure_mpa[0], 12.0)
            self.assertAlmostEqual(result.temperature_c[0], 240.0)


if __name__ == "__main__":
    unittest.main()
