"""Analytic validation checks -- cases with a known exact answer.

1. No production: pressure and temperature must stay exactly constant.
2. Closed mass balance: storage change must equal net cumulative inflow.
3. Exponential Arps decline (b = 0) must match q_i * exp(-Di t), and its
   cumulative must match the analytic integral.
4. Full reinjection with no recharge: pressure must stay constant while
   temperature still falls once breakthrough arrives (mass and energy
   balances decouple in exactly this way).
"""

from __future__ import annotations

import math

from .config import ScenarioConfig
from .decline import arps_cumulative, arps_rate
from .scenarios import get_scenario
from .simulation import simulate


def check_no_production() -> dict:
    cfg = get_scenario("baseline")
    cfg.wells.target_rate_kg_s = 0.0
    result = simulate(cfg)
    dp = float(abs(result.pressure_mpa - result.pressure_mpa[0]).max())
    dt = float(abs(result.temperature_c - result.temperature_c[0]).max())
    return {"check": "no_production_constant_state", "max_pressure_change_mpa": dp,
            "max_temperature_change_c": dt, "passed": dp < 1e-9 and dt < 1e-9}


def check_mass_balance() -> dict:
    cfg = get_scenario("baseline")
    result = simulate(cfg)
    residual = result.mass_balance_residual_kg()
    scale = float(result.cumulative_produced_kg[-1])
    return {"check": "closed_mass_balance", "residual_kg": residual,
            "relative_residual": abs(residual) / scale,
            "passed": abs(residual) / scale < 1e-6}


def check_exponential_decline() -> dict:
    qi, di = 270.0, 0.05
    rate_err = max(abs(arps_rate(qi, di, 0.0, t) - qi * math.exp(-di * t))
                   for t in (0.0, 1.0, 5.0, 10.0, 30.0))
    cum_err = abs(arps_cumulative(qi, di, 0.0, 10.0)
                  - qi / di * (1.0 - math.exp(-di * 10.0)))
    return {"check": "arps_exponential_matches_analytic", "max_rate_error": rate_err,
            "cumulative_error": cum_err, "passed": rate_err < 1e-9 and cum_err < 1e-9}


def check_full_reinjection() -> dict:
    cfg = get_scenario("baseline")
    cfg.wells.reinjection_fraction = 1.0
    cfg.reservoir.recharge_coefficient_kg_s_per_pa = 0.0
    result = simulate(cfg)
    dp = float(abs(result.pressure_mpa - result.pressure_mpa[0]).max())
    cooling = float(result.temperature_c[0] - result.temperature_c[-1])
    return {"check": "full_reinjection_pressure_constant_but_cools",
            "max_pressure_change_mpa": dp, "temperature_drop_c": cooling,
            "passed": dp < 1e-6 and cooling > 1.0}


def run_all_validations() -> list[dict]:
    return [check_no_production(), check_mass_balance(),
            check_exponential_decline(), check_full_reinjection()]
