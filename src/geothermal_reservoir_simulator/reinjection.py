"""Reinjection and simplified thermal breakthrough.

Injected brine is cold.  Until the cooled front reaches the producers the
injectate is reheated by rock along the flow path and arrives effectively at
reservoir temperature; after breakthrough it arrives progressively colder.
The breakthrough factor ramps with cumulative injected mass relative to the
thermally retarded swept pore mass -- the classic lumped-parameter shortcut
for a process that otherwise needs a 3-D thermal-front simulation.
"""

from __future__ import annotations

import math

from .config import ReservoirConfig


def pore_fluid_mass_kg(res: ReservoirConfig) -> float:
    return res.volume_m3 * res.porosity * res.fluid_density_kg_m3


def thermal_capacity_j_per_k(res: ReservoirConfig) -> float:
    """Heat capacity of rock + pore fluid in the whole reservoir volume."""
    rock = (1.0 - res.porosity) * res.rock_density_kg_m3 * res.rock_heat_capacity_j_kg_k
    fluid = res.porosity * res.fluid_density_kg_m3 * res.fluid_heat_capacity_j_kg_k
    return res.volume_m3 * (rock + fluid)


def thermal_retardation(res: ReservoirConfig) -> float:
    """How much slower the thermal front moves than the fluid front (> 1)."""
    fluid_capacity = pore_fluid_mass_kg(res) * res.fluid_heat_capacity_j_kg_k
    return thermal_capacity_j_per_k(res) / fluid_capacity


def breakthrough_mass_kg(res: ReservoirConfig) -> float:
    """Cumulative injected mass at which cooling starts to reach producers."""
    return res.swept_fraction * pore_fluid_mass_kg(res) * thermal_retardation(res)


def breakthrough_factor(cumulative_injected_kg: float, res: ReservoirConfig) -> float:
    """0 before breakthrough, ramping towards 1 as cold water arrives."""
    threshold = breakthrough_mass_kg(res)
    excess = cumulative_injected_kg - threshold
    if excess <= 0:
        return 0.0
    mixing_mass = 0.5 * threshold
    return 1.0 - math.exp(-excess / mixing_mass)


def effective_injection_temperature_c(reservoir_temp_c: float, factor: float,
                                      res: ReservoirConfig) -> float:
    """Temperature at which injectate effectively enters the producing volume."""
    return reservoir_temp_c - factor * (reservoir_temp_c - res.injection_temperature_c)
