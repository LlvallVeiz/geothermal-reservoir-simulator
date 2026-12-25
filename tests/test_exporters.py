import csv
import json
import tempfile
import unittest
from pathlib import Path

from geothermal_reservoir_simulator.economics import compute_economics
from geothermal_reservoir_simulator.exporters import COLUMNS, result_to_dict, write_csv, write_json
from geothermal_reservoir_simulator.report import markdown_report, write_report
from geothermal_reservoir_simulator.scenarios import builtin_scenarios, get_scenario
from geothermal_reservoir_simulator.simulation import simulate


class TestExporters(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cfg = get_scenario("baseline")
        cls.cfg.years = 3.0
        cls.result = simulate(cls.cfg)
        cls.econ = compute_economics(cls.result, cls.cfg)

    def test_csv_round_trip(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = write_csv(self.result, Path(tmp) / "out.csv")
            rows = list(csv.reader(path.open()))
        self.assertEqual(rows[0], COLUMNS)
        self.assertEqual(len(rows), 3 * 12 + 2)  # header + monthly rows incl. t=0
        self.assertAlmostEqual(float(rows[1][1]), 12.0)  # initial pressure

    def test_json_structure(self):
        data = result_to_dict(self.result, self.econ)
        self.assertIn("summary", data)
        self.assertIn("economics", data)
        self.assertEqual(len(data["series"]["time_years"]), 37)
        json.dumps(data)  # must be serialisable

    def test_write_json_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = write_json(self.result, Path(tmp) / "nested" / "out.json", self.econ)
            loaded = json.loads(path.read_text())
        self.assertEqual(loaded["config"]["name"], "baseline")

    def test_markdown_report_lists_scenarios(self):
        results, economics = {}, {}
        for name, cfg in builtin_scenarios().items():
            cfg.years = 5.0
            results[name] = simulate(cfg)
            economics[name] = compute_economics(results[name], cfg)
        report = markdown_report(results, economics)
        for name in results:
            self.assertIn(name, report)
        self.assertIn("LCOE", report)
        with tempfile.TemporaryDirectory() as tmp:
            path = write_report(results, economics, Path(tmp) / "report.md")
            self.assertTrue(path.exists())


if __name__ == "__main__":
    unittest.main()
