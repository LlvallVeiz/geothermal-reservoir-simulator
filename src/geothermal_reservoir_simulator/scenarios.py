"""Built-in development scenarios.

Each scenario starts from the same reservoir and changes only the operating
strategy, so differences in the output are attributable to the strategy:

* ``baseline``               -- 6 wells, 75% reinjection, no make-up drilling.
* ``high-reinjection``       -- 95% reinjection: pressure support vs faster
                                thermal breakthrough.
* ``aggressive-production``  -- higher target rate from more wells, only 50%
                                reinjection: fast early power, steep drawdown.
* ``make-up-wells``          -- baseline plus 2 make-up wells every 5 years
                                to offset Arps decline.
"""

from __future__ import annotations

from .config import ScenarioConfig
from .errors import ConfigError


def builtin_scenarios() -> dict[str, ScenarioConfig]:
    baseline = ScenarioConfig(name="baseline")

    high = baseline.clone("high-reinjection")
    high.wells.reinjection_fraction = 0.95

    aggressive = baseline.clone("aggressive-production")
    aggressive.wells.production_wells = 10
    aggressive.wells.target_rate_kg_s = 400.0
    aggressive.wells.reinjection_fraction = 0.50

    makeup = baseline.clone("make-up-wells")
    makeup.wells.reinjection_fraction = 0.80
    makeup.wells.makeup_wells = [{"year": y, "wells": 2} for y in (5, 10, 15, 20, 25)]

    return {cfg.name: cfg for cfg in (baseline, high, aggressive, makeup)}


def get_scenario(name: str) -> ScenarioConfig:
    scenarios = builtin_scenarios()
    if name not in scenarios:
        raise ConfigError(
            f"unknown scenario {name!r}; choose from {sorted(scenarios)}")
    return scenarios[name].clone()
