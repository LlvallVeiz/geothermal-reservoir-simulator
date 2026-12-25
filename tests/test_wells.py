import unittest

from geothermal_reservoir_simulator.config import WellConfig
from geothermal_reservoir_simulator.wells import (
    active_wells,
    build_cohorts,
    capacity_kg_s,
    production_rate_kg_s,
    productivity_limit_kg_s,
)


class TestWells(unittest.TestCase):
    def setUp(self):
        self.wells = WellConfig()
        self.cohorts = build_cohorts(self.wells)

    def test_initial_capacity(self):
        self.assertAlmostEqual(capacity_kg_s(self.cohorts, self.wells, 0.0), 270.0)

    def test_capacity_declines(self):
        self.assertLess(capacity_kg_s(self.cohorts, self.wells, 10.0), 270.0)

    def test_productivity_limit_scales_with_drawdown(self):
        self.assertAlmostEqual(
            productivity_limit_kg_s(self.wells, 6, 12.0), 6 * 6.0 * 8.0)
        self.assertEqual(productivity_limit_kg_s(self.wells, 6, 3.0), 0.0)

    def test_production_is_min_of_limits(self):
        # Target 250 < capacity 270 < PI limit 288 at t=0.
        self.assertAlmostEqual(
            production_rate_kg_s(self.wells, self.cohorts, 0.0, 12.0), 250.0)
        # Low pressure: PI limit binds.
        self.assertAlmostEqual(
            production_rate_kg_s(self.wells, self.cohorts, 0.0, 6.0), 72.0)

    def test_zero_target_means_no_production(self):
        wells = WellConfig(target_rate_kg_s=0.0)
        self.assertEqual(production_rate_kg_s(wells, build_cohorts(wells), 0.0, 12.0), 0.0)

    def test_makeup_wells_add_capacity_and_count(self):
        wells = WellConfig(makeup_wells=[{"year": 5, "wells": 2}])
        cohorts = build_cohorts(wells)
        self.assertEqual(active_wells(cohorts, 4.9), 6)
        self.assertEqual(active_wells(cohorts, 5.0), 8)
        self.assertGreater(capacity_kg_s(cohorts, wells, 5.0),
                           capacity_kg_s(self.cohorts, self.wells, 5.0))


if __name__ == "__main__":
    unittest.main()
