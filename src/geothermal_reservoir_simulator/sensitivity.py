"""One-at-a-time sensitivity sweeps over the three classic unknowns.

* Permeability -- not a direct lumped-model input, so it scales the two
  quantities permeability controls: well productivity index and natural
  recharge coefficient.
* Reservoir volume -- scales storage, heat capacity and breakthrough mass.
* Initial temperature -- the resource quality itself.
"""

from __future__ import annotations

from .config import ScenarioConfig
from .economics import compute_economics
from .errors import ConfigError
from .simulation import simulate

PARAMETERS = ("permeability_factor", "volume_factor", "initial_temperature_c")


def varied_config(base: ScenarioConfig, parameter: str, value: float) -> ScenarioConfig:
    cfg = base.clone(f"{base.name}:{parameter}={value}")
    if parameter == "permeability_factor":
        cfg.wells.productivity_index_kg_s_per_mpa *= value
        cfg.reservoir.recharge_coefficient_kg_s_per_pa *= value
    elif parameter == "volume_factor":
        cfg.reservoir.volume_m3 *= value
    elif parameter == "initial_temperature_c":
        cfg.reservoir.initial_temperature_c = value
    else:
        raise ConfigError(f"unknown sensitivity parameter {parameter!r}; choose from {PARAMETERS}")
    cfg.validate()
    return cfg


def sweep(base: ScenarioConfig, parameter: str, values: list[float]) -> list[dict]:
    rows = []
    for value in values:
        cfg = varied_config(base, parameter, value)
        result = simulate(cfg)
        summary = result.summary()
        rows.append({
            "parameter": parameter,
            "value": value,
            "final_pressure_mpa": summary["final_pressure_mpa"],
            "final_temperature_c": summary["final_temperature_c"],
            "final_power_mw": summary["final_power_mw"],
            "gross_energy_gwh": summary["gross_energy_gwh"],
            "lcoe_usd_per_mwh": compute_economics(result, cfg).lcoe_usd_per_mwh,
        })
    return rows


def default_sensitivity(base: ScenarioConfig) -> dict[str, list[dict]]:
    return {
        "permeability_factor": sweep(base, "permeability_factor", [0.5, 1.0, 2.0]),
        "volume_factor": sweep(base, "volume_factor", [0.5, 1.0, 2.0]),
        "initial_temperature_c": sweep(base, "initial_temperature_c", [220.0, 240.0, 260.0]),
    }
