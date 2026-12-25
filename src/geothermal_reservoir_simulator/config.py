"""Scenario configuration: typed dataclasses with validation and JSON I/O.

A scenario is four blocks -- reservoir, wells, plant, economics -- plus the
simulation horizon.  Every field has a physically sensible default for a
medium-temperature liquid-dominated field so a scenario file only needs to
state what it changes.
"""

from __future__ import annotations

import copy
import json
from dataclasses import asdict, dataclass, field
from pathlib import Path

from .errors import ConfigError


@dataclass
class ReservoirConfig:
    volume_m3: float = 1.5e9            # bulk reservoir volume (area x thickness)
    porosity: float = 0.08
    rock_density_kg_m3: float = 2700.0
    rock_heat_capacity_j_kg_k: float = 900.0
    fluid_density_kg_m3: float = 900.0
    fluid_heat_capacity_j_kg_k: float = 4180.0
    total_compressibility_per_pa: float = 1.5e-8  # effective, incl. two-phase storage
    initial_pressure_mpa: float = 12.0
    initial_temperature_c: float = 240.0
    recharge_coefficient_kg_s_per_pa: float = 4.0e-5  # natural recharge vs drawdown
    conductive_heat_transfer_w_per_k: float = 5.0e5    # heat inflow from surroundings
    swept_fraction: float = 0.03        # pore fraction swept before thermal breakthrough
    injection_temperature_c: float = 70.0

    def validate(self) -> None:
        if self.volume_m3 <= 0:
            raise ConfigError("reservoir volume_m3 must be positive")
        if not 0.0 < self.porosity < 1.0:
            raise ConfigError("porosity must lie between 0 and 1")
        if self.total_compressibility_per_pa <= 0:
            raise ConfigError("total_compressibility_per_pa must be positive")
        if self.initial_pressure_mpa <= 0:
            raise ConfigError("initial_pressure_mpa must be positive")
        if self.injection_temperature_c >= self.initial_temperature_c:
            raise ConfigError("injection temperature must be below reservoir temperature")
        if not 0.0 < self.swept_fraction <= 1.0:
            raise ConfigError("swept_fraction must lie in (0, 1]")


@dataclass
class WellConfig:
    production_wells: int = 6
    target_rate_kg_s: float = 250.0
    initial_rate_per_well_kg_s: float = 45.0
    productivity_index_kg_s_per_mpa: float = 6.0   # per well
    min_flowing_pressure_mpa: float = 4.0
    arps_decline_per_year: float = 0.03            # nominal decline Di
    arps_b: float = 0.4                            # 0 = exponential, 1 = harmonic
    reinjection_fraction: float = 0.75
    makeup_wells: list = field(default_factory=list)  # [{"year": 5, "wells": 2}, ...]

    def validate(self) -> None:
        if self.production_wells < 0:
            raise ConfigError("production_wells cannot be negative")
        if self.target_rate_kg_s < 0:
            raise ConfigError("target_rate_kg_s cannot be negative")
        if not 0.0 <= self.reinjection_fraction <= 1.0:
            raise ConfigError("reinjection_fraction must lie in [0, 1]")
        if not 0.0 <= self.arps_b <= 2.0:
            raise ConfigError("arps_b must lie in [0, 2]")
        if self.arps_decline_per_year < 0:
            raise ConfigError("arps_decline_per_year cannot be negative")
        for entry in self.makeup_wells:
            if entry.get("year", -1) < 0 or entry.get("wells", 0) <= 0:
                raise ConfigError(f"invalid makeup well entry: {entry!r}")


@dataclass
class PlantConfig:
    plant_type: str = "auto"        # "auto" | "flash" | "orc"
    reject_temperature_c: float = 40.0
    capacity_factor: float = 0.92

    def validate(self) -> None:
        if self.plant_type not in ("auto", "flash", "orc"):
            raise ConfigError("plant_type must be 'auto', 'flash' or 'orc'")
        if not 0.0 < self.capacity_factor <= 1.0:
            raise ConfigError("capacity_factor must lie in (0, 1]")


@dataclass
class EconomicsConfig:
    well_cost_usd: float = 4.0e6
    plant_cost_usd_per_kw: float = 2500.0
    fixed_opex_fraction_of_capex: float = 0.015
    variable_opex_usd_per_mwh: float = 8.0
    discount_rate: float = 0.08

    def validate(self) -> None:
        if self.well_cost_usd < 0 or self.plant_cost_usd_per_kw < 0:
            raise ConfigError("capital costs cannot be negative")
        if not 0.0 <= self.discount_rate < 1.0:
            raise ConfigError("discount_rate must lie in [0, 1)")


@dataclass
class ScenarioConfig:
    name: str = "baseline"
    years: float = 30.0
    reservoir: ReservoirConfig = field(default_factory=ReservoirConfig)
    wells: WellConfig = field(default_factory=WellConfig)
    plant: PlantConfig = field(default_factory=PlantConfig)
    economics: EconomicsConfig = field(default_factory=EconomicsConfig)

    def validate(self) -> None:
        if self.years <= 0:
            raise ConfigError("years must be positive")
        self.reservoir.validate()
        self.wells.validate()
        self.plant.validate()
        self.economics.validate()
        if self.wells.min_flowing_pressure_mpa >= self.reservoir.initial_pressure_mpa:
            raise ConfigError("min flowing pressure must be below initial pressure")

    def clone(self, name: str | None = None) -> "ScenarioConfig":
        cfg = copy.deepcopy(self)
        if name is not None:
            cfg.name = name
        return cfg

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "ScenarioConfig":
        known = {"name", "years", "reservoir", "wells", "plant", "economics"}
        unknown = set(data) - known
        if unknown:
            raise ConfigError(f"unknown scenario keys: {sorted(unknown)}")
        cfg = cls(
            name=data.get("name", "custom"),
            years=float(data.get("years", 30.0)),
            reservoir=ReservoirConfig(**data.get("reservoir", {})),
            wells=WellConfig(**data.get("wells", {})),
            plant=PlantConfig(**data.get("plant", {})),
            economics=EconomicsConfig(**data.get("economics", {})),
        )
        cfg.validate()
        return cfg

    @classmethod
    def from_json_file(cls, path: str | Path) -> "ScenarioConfig":
        return cls.from_dict(json.loads(Path(path).read_text(encoding="utf-8")))
