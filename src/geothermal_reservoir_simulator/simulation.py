"""Time integration of the lumped reservoir model (classical RK4, monthly steps)."""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from .config import ScenarioConfig
from .errors import SimulationError
from .reservoir import derivatives, storage_coefficient_kg_per_pa
from .units import SECONDS_PER_YEAR, mpa_to_pa, pa_to_mpa
from .wells import build_cohorts


@dataclass
class SimulationResult:
    config: ScenarioConfig
    time_years: np.ndarray
    pressure_mpa: np.ndarray
    temperature_c: np.ndarray
    production_kg_s: np.ndarray
    reinjection_kg_s: np.ndarray
    recharge_kg_s: np.ndarray
    breakthrough_factor: np.ndarray
    power_mw: np.ndarray
    cumulative_produced_kg: np.ndarray
    cumulative_reinjected_kg: np.ndarray
    cumulative_recharge_kg: np.ndarray
    cumulative_energy_mwh: np.ndarray = field(default=None)

    def summary(self) -> dict:
        """Headline numbers for reports and the README."""
        first_year = self.time_years <= 1.0
        return {
            "scenario": self.config.name,
            "years": float(self.time_years[-1]),
            "initial_pressure_mpa": float(self.pressure_mpa[0]),
            "final_pressure_mpa": float(self.pressure_mpa[-1]),
            "min_pressure_mpa": float(self.pressure_mpa.min()),
            "initial_temperature_c": float(self.temperature_c[0]),
            "final_temperature_c": float(self.temperature_c[-1]),
            "initial_power_mw": float(self.power_mw[0]),
            "mean_power_first_year_mw": float(self.power_mw[first_year].mean()),
            "final_power_mw": float(self.power_mw[-1]),
            "peak_power_mw": float(self.power_mw.max()),
            "initial_production_kg_s": float(self.production_kg_s[0]),
            "final_production_kg_s": float(self.production_kg_s[-1]),
            "total_produced_mt": float(self.cumulative_produced_kg[-1] / 1e9),
            "total_reinjected_mt": float(self.cumulative_reinjected_kg[-1] / 1e9),
            "gross_energy_gwh": float(self.cumulative_energy_mwh[-1] / 1000.0),
            "final_breakthrough_factor": float(self.breakthrough_factor[-1]),
        }

    def mass_balance_residual_kg(self) -> float:
        """Storage change minus net inflow; zero for a perfectly closed balance."""
        storage_change = storage_coefficient_kg_per_pa(self.config.reservoir) * (
            mpa_to_pa(self.pressure_mpa[-1]) - mpa_to_pa(self.pressure_mpa[0])
        )
        net_inflow = (self.cumulative_reinjected_kg[-1] + self.cumulative_recharge_kg[-1]
                      - self.cumulative_produced_kg[-1])
        return float(storage_change - net_inflow)


def simulate(config: ScenarioConfig, steps_per_year: int = 12) -> SimulationResult:
    """Run one scenario.  RK4 with monthly steps is far more than accurate
    enough for the slow (year-scale) dynamics of a lumped reservoir."""
    config.validate()
    cohorts = build_cohorts(config.wells)
    n_steps = int(round(config.years * steps_per_year))
    dt_years = 1.0 / steps_per_year  # exact grid: final time lands on config.years
    dt_seconds = dt_years * SECONDS_PER_YEAR

    state = [mpa_to_pa(config.reservoir.initial_pressure_mpa),
             config.reservoir.initial_temperature_c, 0.0, 0.0, 0.0, 0.0]
    rows = []

    def record(t_years: float, st: list[float]) -> None:
        _, flows = derivatives(st, t_years, config, cohorts)
        rows.append((t_years, pa_to_mpa(st[0]), st[1], flows["production_kg_s"],
                     flows["reinjection_kg_s"], flows["recharge_kg_s"],
                     flows["breakthrough_factor"], flows["power_mw"],
                     st[2], st[3], st[4], st[5]))

    record(0.0, state)
    for step in range(n_steps):
        t = step * dt_years
        k1, _ = derivatives(state, t, config, cohorts)
        s2 = [s + 0.5 * dt_seconds * k for s, k in zip(state, k1)]
        k2, _ = derivatives(s2, t + 0.5 * dt_years, config, cohorts)
        s3 = [s + 0.5 * dt_seconds * k for s, k in zip(state, k2)]
        k3, _ = derivatives(s3, t + 0.5 * dt_years, config, cohorts)
        s4 = [s + dt_seconds * k for s, k in zip(state, k3)]
        k4, _ = derivatives(s4, t + dt_years, config, cohorts)
        state = [s + dt_seconds * (a + 2 * b + 2 * c + d) / 6.0
                 for s, a, b, c, d in zip(state, k1, k2, k3, k4)]
        if not np.all(np.isfinite(state)) or state[0] <= 0:
            raise SimulationError(f"non-physical state at year {t + dt_years:.2f}: {state}")
        record(t + dt_years, state)

    cols = list(zip(*rows))
    names = ["time_years", "pressure_mpa", "temperature_c", "production_kg_s",
             "reinjection_kg_s", "recharge_kg_s", "breakthrough_factor", "power_mw",
             "cumulative_produced_kg", "cumulative_reinjected_kg",
             "cumulative_recharge_kg", "cumulative_energy_mwh"]
    arrays = {name: np.asarray(col, dtype=float) for name, col in zip(names, cols)}
    return SimulationResult(config=config, **arrays)
