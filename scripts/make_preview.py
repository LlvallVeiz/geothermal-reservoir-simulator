#!/usr/bin/env python3
"""Regenerate assets/preview.png from a real run of three scenarios."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from geothermal_reservoir_simulator.cli import PREVIEW_SCENARIOS  # noqa: E402
from geothermal_reservoir_simulator.plotting import save_preview  # noqa: E402
from geothermal_reservoir_simulator.scenarios import get_scenario  # noqa: E402
from geothermal_reservoir_simulator.simulation import simulate  # noqa: E402


def main() -> int:
    results = {name: simulate(get_scenario(name)) for name in PREVIEW_SCENARIOS}
    path = save_preview(results, ROOT / "assets" / "preview.png")
    print(f"wrote {path} ({path.stat().st_size} bytes)")
    for name, result in results.items():
        s = result.summary()
        print(f"{name}: power {s['initial_power_mw']:.1f} -> {s['final_power_mw']:.1f} MW, "
              f"P {s['final_pressure_mpa']:.2f} MPa, T {s['final_temperature_c']:.1f} C")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
