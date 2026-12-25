import json
import tempfile
import unittest
from pathlib import Path

from geothermal_reservoir_simulator.config import ScenarioConfig
from geothermal_reservoir_simulator.errors import ConfigError


class TestConfig(unittest.TestCase):
    def test_defaults_are_valid(self):
        ScenarioConfig().validate()

    def test_round_trip_dict(self):
        cfg = ScenarioConfig(name="x")
        cfg.wells.reinjection_fraction = 0.9
        clone = ScenarioConfig.from_dict(cfg.to_dict())
        self.assertEqual(clone.name, "x")
        self.assertAlmostEqual(clone.wells.reinjection_fraction, 0.9)

    def test_partial_dict_uses_defaults(self):
        cfg = ScenarioConfig.from_dict({"wells": {"target_rate_kg_s": 100.0}})
        self.assertEqual(cfg.wells.target_rate_kg_s, 100.0)
        self.assertEqual(cfg.reservoir.initial_temperature_c, 240.0)

    def test_unknown_key_rejected(self):
        with self.assertRaises(ConfigError):
            ScenarioConfig.from_dict({"bogus": {}})

    def test_invalid_porosity_rejected(self):
        with self.assertRaises(ConfigError):
            ScenarioConfig.from_dict({"reservoir": {"porosity": 1.5}})

    def test_invalid_reinjection_fraction_rejected(self):
        with self.assertRaises(ConfigError):
            ScenarioConfig.from_dict({"wells": {"reinjection_fraction": 1.2}})

    def test_injection_hotter_than_reservoir_rejected(self):
        with self.assertRaises(ConfigError):
            ScenarioConfig.from_dict({"reservoir": {"injection_temperature_c": 300.0}})

    def test_json_file_loading(self):
        cfg = ScenarioConfig(name="from-file")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "scenario.json"
            path.write_text(json.dumps(cfg.to_dict()))
            loaded = ScenarioConfig.from_json_file(path)
        self.assertEqual(loaded.name, "from-file")

    def test_clone_is_independent(self):
        cfg = ScenarioConfig()
        clone = cfg.clone("copy")
        clone.wells.target_rate_kg_s = 1.0
        self.assertNotEqual(cfg.wells.target_rate_kg_s, 1.0)
        self.assertEqual(clone.name, "copy")


if __name__ == "__main__":
    unittest.main()
