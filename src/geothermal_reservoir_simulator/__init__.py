"""Lumped-parameter geothermal reservoir simulator.

Mass + energy balance tank model with Arps well decline, productivity-index
limits, reinjection with thermal breakthrough, flash/ORC conversion and
screening-level LCOE economics.
"""

from .config import (
    EconomicsConfig,
    PlantConfig,
    ReservoirConfig,
    ScenarioConfig,
    WellConfig,
)
from .economics import EconomicsResult, compute_economics
from .scenarios import builtin_scenarios, get_scenario
from .simulation import SimulationResult, simulate

__version__ = "1.0.0"
__all__ = [
    "EconomicsConfig", "EconomicsResult", "PlantConfig", "ReservoirConfig",
    "ScenarioConfig", "SimulationResult", "WellConfig", "builtin_scenarios",
    "compute_economics", "get_scenario", "simulate",
]
