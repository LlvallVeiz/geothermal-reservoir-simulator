"""Production-well cohorts: Arps capacity and productivity-index limits.

Wells drilled together form a cohort whose capacity follows one Arps curve;
make-up wells drilled later start a fresh cohort.  Independently, the total
rate cannot exceed what the productivity index allows at the current
reservoir pressure above the minimum flowing bottom-hole pressure.
"""

from __future__ import annotations

from dataclasses import dataclass

from .config import WellConfig
from .decline import arps_rate


@dataclass(frozen=True)
class WellCohort:
    start_year: float
    wells: int
    initial_rate_kg_s: float


def build_cohorts(wells: WellConfig) -> list[WellCohort]:
    cohorts = []
    if wells.production_wells > 0:
        cohorts.append(
            WellCohort(0.0, wells.production_wells,
                       wells.production_wells * wells.initial_rate_per_well_kg_s)
        )
    for entry in wells.makeup_wells:
        cohorts.append(
            WellCohort(float(entry["year"]), int(entry["wells"]),
                       int(entry["wells"]) * wells.initial_rate_per_well_kg_s)
        )
    return cohorts


def active_wells(cohorts: list[WellCohort], t_years: float) -> int:
    return sum(c.wells for c in cohorts if t_years >= c.start_year)


def capacity_kg_s(cohorts: list[WellCohort], wells: WellConfig, t_years: float) -> float:
    """Combined Arps capacity of all cohorts drilled by ``t_years``."""
    total = 0.0
    for cohort in cohorts:
        age = t_years - cohort.start_year
        if age >= 0:
            total += arps_rate(cohort.initial_rate_kg_s,
                               wells.arps_decline_per_year, wells.arps_b, age)
    return total


def productivity_limit_kg_s(wells: WellConfig, n_active: int, pressure_mpa: float) -> float:
    """Maximum rate the productivity index sustains at this reservoir pressure."""
    drawdown = max(pressure_mpa - wells.min_flowing_pressure_mpa, 0.0)
    return n_active * wells.productivity_index_kg_s_per_mpa * drawdown


def production_rate_kg_s(wells: WellConfig, cohorts: list[WellCohort],
                         t_years: float, pressure_mpa: float) -> float:
    """Actual production: the smallest of target, Arps capacity and PI limit."""
    if wells.target_rate_kg_s <= 0:
        return 0.0
    return min(
        wells.target_rate_kg_s,
        capacity_kg_s(cohorts, wells, t_years),
        productivity_limit_kg_s(wells, active_wells(cohorts, t_years), pressure_mpa),
    )
