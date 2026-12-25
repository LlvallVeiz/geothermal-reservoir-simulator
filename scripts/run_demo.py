#!/usr/bin/env python3
"""Demo: run all four scenarios, print the comparison table, write outputs.

Usage:  python3 scripts/run_demo.py [output_dir]   (default: out/)
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from geothermal_reservoir_simulator.economics import compute_economics  # noqa: E402
from geothermal_reservoir_simulator.exporters import write_csv, write_json  # noqa: E402
from geothermal_reservoir_simulator.report import write_report  # noqa: E402
from geothermal_reservoir_simulator.scenarios import builtin_scenarios  # noqa: E402
from geothermal_reservoir_simulator.simulation import simulate  # noqa: E402


def main() -> int:
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("out")
    results, economics = {}, {}
    print(f"{'scenario':<24}{'power 0->30y (MW)':<22}{'P final (MPa)':<15}"
          f"{'T final (C)':<13}{'energy (GWh)':<14}{'LCOE ($/MWh)'}")
    for name, cfg in builtin_scenarios().items():
        results[name] = simulate(cfg)
        economics[name] = compute_economics(results[name], cfg)
        s = results[name].summary()
        print(f"{name:<24}{s['initial_power_mw']:.1f} -> {s['final_power_mw']:<13.1f}"
              f"{s['final_pressure_mpa']:<15.2f}{s['final_temperature_c']:<13.1f}"
              f"{s['gross_energy_gwh']:<14.0f}{economics[name].lcoe_usd_per_mwh:.1f}")
        write_csv(results[name], out / f"{name}.csv")
        write_json(results[name], out / f"{name}.json", economics[name])
    write_report(results, economics, out / "report.md")
    print(f"\nCSV/JSON per scenario + report.md written to {out}/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
