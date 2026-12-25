import unittest

from geothermal_reservoir_simulator.economics import annual_energy_mwh, compute_economics
from geothermal_reservoir_simulator.scenarios import get_scenario
from geothermal_reservoir_simulator.simulation import simulate


class TestEconomics(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cfg = get_scenario("baseline")
        cls.result = simulate(cls.cfg)
        cls.econ = compute_economics(cls.result, cls.cfg)

    def test_capex_components_add_up(self):
        self.assertAlmostEqual(self.econ.capex_usd,
                               self.econ.well_capex_usd + self.econ.plant_capex_usd)
        self.assertAlmostEqual(self.econ.well_capex_usd, 6 * 4.0e6)

    def test_lcoe_in_plausible_range(self):
        self.assertTrue(20.0 < self.econ.lcoe_usd_per_mwh < 250.0)

    def test_discounted_energy_below_total(self):
        self.assertLess(self.econ.discounted_energy_mwh, self.econ.total_energy_mwh)

    def test_zero_discount_rate(self):
        cfg = get_scenario("baseline")
        cfg.economics.discount_rate = 0.0
        econ = compute_economics(simulate(cfg), cfg)
        self.assertAlmostEqual(econ.discounted_energy_mwh, econ.total_energy_mwh, places=3)

    def test_higher_well_cost_raises_lcoe(self):
        cfg = get_scenario("baseline")
        cfg.economics.well_cost_usd *= 3
        econ = compute_economics(simulate(cfg), cfg)
        self.assertGreater(econ.lcoe_usd_per_mwh, self.econ.lcoe_usd_per_mwh)

    def test_makeup_wells_cost_money(self):
        cfg = get_scenario("make-up-wells")
        econ = compute_economics(simulate(cfg), cfg)
        self.assertGreater(econ.makeup_well_npv_usd, 0.0)
        self.assertEqual(self.econ.makeup_well_npv_usd, 0.0)

    def test_annual_energy_shape(self):
        midpoints, energy = annual_energy_mwh(self.result)
        self.assertEqual(len(midpoints), 30)
        self.assertTrue(all(e > 0 for e in energy))
        self.assertGreater(energy[0], energy[-1])  # declining field


if __name__ == "__main__":
    unittest.main()
