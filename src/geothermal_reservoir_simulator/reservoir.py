"""Lumped-parameter reservoir: one tank, mass balance + energy balance.

Following the lumped-parameter tradition (Axelsson and co-workers), the
reservoir is a single well-mixed volume characterised by pressure P and
temperature T:

* Mass:    S dP/dt = m_reinjection + m_recharge - m_production,
           with storage coefficient S = V * phi * rho * c_t  [kg/Pa].
* Energy:  C dT/dt = m_reinj cp (T_inj,eff - T) + m_rech cp (T0 - T)
                     + UA (T0 - T),
           with C the rock+fluid heat capacity.  Production removes fluid
           at T, so it does not by itself change the temperature of what
           remains; cooling comes from cold injectate after thermal
           breakthrough, partly offset by hot natural recharge and
           conductive heat inflow from the surrounding rock.
"""

from __future__ import annotations

from .config import ReservoirConfig, ScenarioConfig
from .reinjection import (
    breakthrough_factor,
    effective_injection_temperature_c,
    thermal_capacity_j_per_k,
)
from .units import mpa_to_pa, pa_to_mpa
from .wells import WellCohort, production_rate_kg_s


def storage_coefficient_kg_per_pa(res: ReservoirConfig) -> float:
    return (res.volume_m3 * res.porosity * res.fluid_density_kg_m3
            * res.total_compressibility_per_pa)


def recharge_rate_kg_s(res: ReservoirConfig, pressure_pa: float) -> float:
    """Natural recharge proportional to drawdown below initial pressure."""
    return res.recharge_coefficient_kg_s_per_pa * (mpa_to_pa(res.initial_pressure_mpa) - pressure_pa)


def derivatives(state: list[float], t_years: float, config: ScenarioConfig,
                cohorts: list[WellCohort]) -> tuple[list[float], dict]:
    """Time derivatives (per second) plus a snapshot of the flow rates.

    State vector: [pressure Pa, temperature C, cumulative produced kg,
    cumulative reinjected kg, cumulative recharge kg, cumulative energy MWh].
    """
    from .conversion import power_mw  # local import avoids a cycle at module load

    pressure_pa, temperature_c, _cum_prod, cum_reinj, _cum_rech, _cum_mwh = state
    res, wells = config.reservoir, config.wells

    m_prod = production_rate_kg_s(wells, cohorts, t_years, pa_to_mpa(pressure_pa))
    m_reinj = wells.reinjection_fraction * m_prod
    m_rech = recharge_rate_kg_s(res, pressure_pa)

    factor = breakthrough_factor(cum_reinj, res)
    t_inj_eff = effective_injection_temperature_c(temperature_c, factor, res)
    cp = res.fluid_heat_capacity_j_kg_k

    d_pressure = (m_reinj + m_rech - m_prod) / storage_coefficient_kg_per_pa(res)
    d_temperature = (
        m_reinj * cp * (t_inj_eff - temperature_c)
        + m_rech * cp * (res.initial_temperature_c - temperature_c)
        + res.conductive_heat_transfer_w_per_k * (res.initial_temperature_c - temperature_c)
    ) / thermal_capacity_j_per_k(res)

    power = power_mw(m_prod, temperature_c, config.plant, cp)
    derivs = [d_pressure, d_temperature, m_prod, m_reinj, m_rech, power / 3600.0]
    flows = {
        "production_kg_s": m_prod,
        "reinjection_kg_s": m_reinj,
        "recharge_kg_s": m_rech,
        "breakthrough_factor": factor,
        "power_mw": power,
    }
    return derivs, flows
