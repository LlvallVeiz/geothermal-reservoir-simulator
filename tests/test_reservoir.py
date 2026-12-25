import unittest

from geothermal_reservoir_simulator.config import ReservoirConfig
from geothermal_reservoir_simulator.reinjection import (
    breakthrough_factor,
    breakthrough_mass_kg,
    effective_injection_temperature_c,
    pore_fluid_mass_kg,
    thermal_capacity_j_per_k,
    thermal_retardation,
)
from geothermal_reservoir_simulator.reservoir import (
    recharge_rate_kg_s,
    storage_coefficient_kg_per_pa,
)
from geothermal_reservoir_simulator.units import mpa_to_pa


class TestReservoirProperties(unittest.TestCase):
    def setUp(self):
        self.res = ReservoirConfig()

    def test_storage_coefficient_positive(self):
        self.assertGreater(storage_coefficient_kg_per_pa(self.res), 0)

    def test_storage_scales_with_volume(self):
        bigger = ReservoirConfig(volume_m3=self.res.volume_m3 * 2)
        self.assertAlmostEqual(storage_coefficient_kg_per_pa(bigger),
                               2 * storage_coefficient_kg_per_pa(self.res))

    def test_recharge_zero_at_initial_pressure(self):
        self.assertEqual(recharge_rate_kg_s(self.res, mpa_to_pa(12.0)), 0.0)

    def test_recharge_grows_with_drawdown(self):
        self.assertGreater(recharge_rate_kg_s(self.res, mpa_to_pa(10.0)),
                           recharge_rate_kg_s(self.res, mpa_to_pa(11.0)))

    def test_thermal_retardation_above_one(self):
        self.assertGreater(thermal_retardation(self.res), 1.0)

    def test_thermal_capacity_includes_rock(self):
        fluid_only = pore_fluid_mass_kg(self.res) * self.res.fluid_heat_capacity_j_kg_k
        self.assertGreater(thermal_capacity_j_per_k(self.res), fluid_only)

    def test_breakthrough_factor_ramps(self):
        threshold = breakthrough_mass_kg(self.res)
        self.assertEqual(breakthrough_factor(0.0, self.res), 0.0)
        self.assertEqual(breakthrough_factor(threshold, self.res), 0.0)
        mid = breakthrough_factor(threshold * 1.5, self.res)
        late = breakthrough_factor(threshold * 4, self.res)
        self.assertTrue(0.0 < mid < late < 1.0)

    def test_effective_injection_temperature(self):
        self.assertEqual(effective_injection_temperature_c(240.0, 0.0, self.res), 240.0)
        self.assertEqual(effective_injection_temperature_c(240.0, 1.0, self.res), 70.0)


if __name__ == "__main__":
    unittest.main()
