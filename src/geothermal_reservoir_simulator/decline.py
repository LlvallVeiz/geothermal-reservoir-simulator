"""Arps decline curves for production-well capacity.

Arps (1945) described well rate decline with three regimes governed by the
exponent ``b``: exponential (b = 0), hyperbolic (0 < b < 1) and harmonic
(b = 1).  Geothermal wells are commonly screened with the same family of
curves before a full numerical model is justified.
"""

from __future__ import annotations

import math


def arps_rate(initial_rate: float, decline_per_year: float, b: float, t_years: float) -> float:
    """Rate at time ``t_years`` for a well/cohort starting at ``initial_rate``."""
    if t_years <= 0 or decline_per_year == 0:
        return float(initial_rate)
    if b == 0.0:
        return initial_rate * math.exp(-decline_per_year * t_years)
    return initial_rate / (1.0 + b * decline_per_year * t_years) ** (1.0 / b)


def arps_cumulative(initial_rate: float, decline_per_year: float, b: float, t_years: float) -> float:
    """Analytic cumulative production (rate x years) from 0 to ``t_years``."""
    if t_years <= 0:
        return 0.0
    if decline_per_year == 0:
        return initial_rate * t_years
    if b == 0.0:
        return initial_rate / decline_per_year * (1.0 - math.exp(-decline_per_year * t_years))
    if b == 1.0:
        return initial_rate / decline_per_year * math.log1p(decline_per_year * t_years)
    exponent = 1.0 - 1.0 / b
    return (
        initial_rate
        / (decline_per_year * (1.0 - b))
        * (1.0 - (1.0 + b * decline_per_year * t_years) ** exponent)
    )


def instantaneous_decline(decline_per_year: float, b: float, t_years: float) -> float:
    """Fractional decline rate D(t) = -(1/q) dq/dt, per year."""
    if decline_per_year == 0:
        return 0.0
    return decline_per_year / (1.0 + b * decline_per_year * max(t_years, 0.0))
