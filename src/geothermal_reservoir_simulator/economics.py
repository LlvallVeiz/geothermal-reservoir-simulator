"""Simple project economics: CAPEX, OPEX, discounted energy and LCOE.

LCOE = (CAPEX + NPV of OPEX and make-up wells) / NPV of generated energy.
Plant CAPEX is sized on first-year mean power; make-up wells are charged in
the year they are drilled.  This is a screening-level model, not a bankable
financial model -- taxes, royalties, steam-field piping and financing
structure are deliberately out of scope.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .config import ScenarioConfig
from .simulation import SimulationResult
from .units import HOURS_PER_YEAR


@dataclass
class EconomicsResult:
    capex_usd: float
    well_capex_usd: float
    plant_capex_usd: float
    makeup_well_npv_usd: float
    opex_npv_usd: float
    discounted_energy_mwh: float
    total_energy_mwh: float
    lcoe_usd_per_mwh: float
    nameplate_mw: float

    def to_dict(self) -> dict:
        return {k: float(v) for k, v in self.__dict__.items()}


def annual_energy_mwh(result: SimulationResult) -> tuple[np.ndarray, np.ndarray]:
    """(year midpoints, energy per year) with the plant capacity factor applied."""
    t, power = result.time_years, result.power_mw
    years = int(round(float(t[-1])))
    midpoints, energy = [], []
    for year in range(years):
        mask = (t >= year) & (t <= year + 1)
        mean_power = np.trapz(power[mask], t[mask])  # MW x years
        midpoints.append(year + 0.5)
        energy.append(mean_power * HOURS_PER_YEAR * result.config.plant.capacity_factor)
    return np.asarray(midpoints), np.asarray(energy)


def compute_economics(result: SimulationResult, config: ScenarioConfig) -> EconomicsResult:
    econ = config.economics
    first_year = result.time_years <= 1.0
    nameplate = float(result.power_mw[first_year].mean())
    well_capex = config.wells.production_wells * econ.well_cost_usd
    plant_capex = nameplate * 1000.0 * econ.plant_cost_usd_per_kw
    capex = well_capex + plant_capex

    midpoints, energy = annual_energy_mwh(result)
    discount = 1.0 / (1.0 + econ.discount_rate) ** midpoints
    discounted_energy = float(np.sum(energy * discount))
    annual_opex = (econ.fixed_opex_fraction_of_capex * capex
                   + econ.variable_opex_usd_per_mwh * energy)
    opex_npv = float(np.sum(annual_opex * discount))

    makeup_npv = sum(
        entry["wells"] * econ.well_cost_usd / (1.0 + econ.discount_rate) ** entry["year"]
        for entry in config.wells.makeup_wells
    )
    lcoe = (capex + makeup_npv + opex_npv) / discounted_energy if discounted_energy > 0 else float("inf")
    return EconomicsResult(
        capex_usd=capex, well_capex_usd=well_capex, plant_capex_usd=plant_capex,
        makeup_well_npv_usd=float(makeup_npv), opex_npv_usd=opex_npv,
        discounted_energy_mwh=discounted_energy, total_energy_mwh=float(energy.sum()),
        lcoe_usd_per_mwh=float(lcoe), nameplate_mw=nameplate,
    )
