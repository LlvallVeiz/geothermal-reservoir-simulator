import unittest

from geothermal_reservoir_simulator.config import PlantConfig
from geothermal_reservoir_simulator.conversion import (
    active_cycle,
    efficiency,
    flash_efficiency,
    orc_efficiency,
    power_mw,
)


class TestConversion(unittest.TestCase):
    def test_flash_needs_hot_resource(self):
        self.assertEqual(flash_efficiency(120.0), 0.0)
        self.assertGreater(flash_efficiency(240.0), 0.0)

    def test_orc_works_cooler_than_flash(self):
        self.assertGreater(orc_efficiency(120.0), 0.0)
        self.assertEqual(orc_efficiency(60.0), 0.0)

    def test_efficiency_rises_with_temperature(self):
        self.assertGreater(flash_efficiency(280.0), flash_efficiency(200.0))
        self.assertGreater(orc_efficiency(180.0), orc_efficiency(120.0))

    def test_efficiency_capped(self):
        self.assertLessEqual(flash_efficiency(400.0), 0.18)
        self.assertLessEqual(orc_efficiency(400.0), 0.14)

    def test_auto_picks_better_cycle(self):
        plant = PlantConfig(plant_type="auto")
        self.assertEqual(active_cycle(240.0, plant), "flash")
        self.assertEqual(active_cycle(130.0, plant), "orc")
        self.assertAlmostEqual(efficiency(240.0, plant), flash_efficiency(240.0))

    def test_power_scales_with_rate_and_temperature(self):
        plant = PlantConfig()
        base = power_mw(250.0, 240.0, plant)
        self.assertAlmostEqual(power_mw(500.0, 240.0, plant), 2 * base)
        self.assertGreater(base, power_mw(250.0, 200.0, plant))
        self.assertEqual(power_mw(0.0, 240.0, plant), 0.0)
        self.assertEqual(power_mw(250.0, 30.0, plant), 0.0)


if __name__ == "__main__":
    unittest.main()
