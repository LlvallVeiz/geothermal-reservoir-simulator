import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from geothermal_reservoir_simulator.cli import main
from geothermal_reservoir_simulator.scenarios import get_scenario


class TestCli(unittest.TestCase):
    def run_cli(self, argv):
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            code = main(argv)
        return code, buffer.getvalue()

    def test_run_scenario(self):
        code, out = self.run_cli(["run", "--scenario", "baseline", "--years", "5"])
        self.assertEqual(code, 0)
        self.assertIn("baseline", out)
        self.assertIn("LCOE", out)

    def test_run_with_output_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, _ = self.run_cli(["run", "--scenario", "high-reinjection",
                                    "--years", "5", "--out", tmp])
            self.assertEqual(code, 0)
            self.assertTrue((Path(tmp) / "high-reinjection.csv").exists())
            data = json.loads((Path(tmp) / "high-reinjection.json").read_text())
            self.assertIn("economics", data)

    def test_run_from_config_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            cfg_path = Path(tmp) / "custom.json"
            cfg = get_scenario("baseline")
            cfg.name = "custom-field"
            cfg.years = 4.0
            cfg_path.write_text(json.dumps(cfg.to_dict()))
            code, out = self.run_cli(["run", "--config", str(cfg_path)])
        self.assertEqual(code, 0)
        self.assertIn("custom-field", out)

    def test_compare(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, out = self.run_cli(["compare", "--years", "5", "--out", tmp])
            self.assertEqual(code, 0)
            self.assertTrue((Path(tmp) / "report.md").exists())
        for name in ("baseline", "high-reinjection", "aggressive-production", "make-up-wells"):
            self.assertIn(name, out)

    def test_sensitivity(self):
        code, out = self.run_cli(["sensitivity", "--years", "10"])
        self.assertEqual(code, 0)
        self.assertIn("permeability_factor", out)
        self.assertIn("volume_factor", out)

    def test_validate(self):
        code, out = self.run_cli(["validate"])
        self.assertEqual(code, 0)
        self.assertIn("PASS", out)
        self.assertNotIn("FAIL", out)


if __name__ == "__main__":
    unittest.main()
