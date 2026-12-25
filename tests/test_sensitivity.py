import unittest

from geothermal_reservoir_simulator.errors import ConfigError
from geothermal_reservoir_simulator.scenarios import get_scenario
from geothermal_reservoir_simulator.sensitivity import default_sensitivity, sweep, varied_config


class TestSensitivity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = get_scenario("baseline")

    def test_permeability_scales_pi_and_recharge(self):
        cfg = varied_config(self.base, "permeability_factor", 2.0)
        self.assertAlmostEqual(cfg.wells.productivity_index_kg_s_per_mpa,
                               2 * self.base.wells.productivity_index_kg_s_per_mpa)
        self.assertAlmostEqual(
            cfg.reservoir.recharge_coefficient_kg_s_per_pa,
            2 * self.base.reservoir.recharge_coefficient_kg_s_per_pa)

    def test_unknown_parameter_rejected(self):
        with self.assertRaises(ConfigError):
            varied_config(self.base, "magic", 1.0)

    def test_bigger_volume_keeps_temperature(self):
        rows = sweep(self.base, "volume_factor", [0.5, 2.0])
        self.assertGreater(rows[1]["final_temperature_c"], rows[0]["final_temperature_c"])

    def test_hotter_resource_makes_more_power(self):
        rows = sweep(self.base, "initial_temperature_c", [220.0, 260.0])
        self.assertGreater(rows[1]["gross_energy_gwh"], rows[0]["gross_energy_gwh"])
        self.assertLess(rows[1]["lcoe_usd_per_mwh"], rows[0]["lcoe_usd_per_mwh"])

    def test_higher_permeability_supports_pressure(self):
        rows = sweep(self.base, "permeability_factor", [0.5, 2.0])
        self.assertGreater(rows[1]["final_pressure_mpa"], rows[0]["final_pressure_mpa"])

    def test_default_sensitivity_covers_three_parameters(self):
        table = default_sensitivity(self.base)
        self.assertEqual(sorted(table), ["initial_temperature_c",
                                         "permeability_factor", "volume_factor"])
        for rows in table.values():
            self.assertEqual(len(rows), 3)


if __name__ == "__main__":
    unittest.main()
