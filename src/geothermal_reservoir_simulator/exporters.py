"""Export simulation results to CSV and JSON (standard library only)."""

from __future__ import annotations

import csv
import json
from pathlib import Path

from .economics import EconomicsResult
from .simulation import SimulationResult

COLUMNS = ["time_years", "pressure_mpa", "temperature_c", "production_kg_s",
           "reinjection_kg_s", "recharge_kg_s", "breakthrough_factor", "power_mw",
           "cumulative_produced_kg", "cumulative_reinjected_kg",
           "cumulative_recharge_kg", "cumulative_energy_mwh"]


def write_csv(result: SimulationResult, path: str | Path) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(COLUMNS)
        for row in zip(*(getattr(result, col) for col in COLUMNS)):
            writer.writerow([f"{value:.6g}" for value in row])
    return path


def result_to_dict(result: SimulationResult,
                   economics: EconomicsResult | None = None) -> dict:
    data = {
        "config": result.config.to_dict(),
        "summary": result.summary(),
        "series": {col: [float(v) for v in getattr(result, col)] for col in COLUMNS},
    }
    if economics is not None:
        data["economics"] = economics.to_dict()
    return data


def write_json(result: SimulationResult, path: str | Path,
               economics: EconomicsResult | None = None) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(result_to_dict(result, economics), indent=2),
                    encoding="utf-8")
    return path
