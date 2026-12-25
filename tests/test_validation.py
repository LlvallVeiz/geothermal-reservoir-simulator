import unittest

from geothermal_reservoir_simulator.validation import (
    check_exponential_decline,
    check_full_reinjection,
    check_mass_balance,
    check_no_production,
    run_all_validations,
)


class TestValidation(unittest.TestCase):
    def test_no_production_state_is_constant(self):
        check = check_no_production()
        self.assertTrue(check["passed"])
        self.assertEqual(check["max_pressure_change_mpa"], 0.0)
        self.assertEqual(check["max_temperature_change_c"], 0.0)

    def test_mass_balance_closes(self):
        check = check_mass_balance()
        self.assertTrue(check["passed"])
        self.assertLess(check["relative_residual"], 1e-9)

    def test_exponential_decline_matches_analytic(self):
        self.assertTrue(check_exponential_decline()["passed"])

    def test_full_reinjection_decouples_pressure_and_temperature(self):
        check = check_full_reinjection()
        self.assertTrue(check["passed"])
        self.assertGreater(check["temperature_drop_c"], 1.0)

    def test_all_validations_pass(self):
        checks = run_all_validations()
        self.assertEqual(len(checks), 4)
        self.assertTrue(all(c["passed"] for c in checks))


if __name__ == "__main__":
    unittest.main()
