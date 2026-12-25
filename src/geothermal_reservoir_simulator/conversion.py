"""Surface conversion: flash vs binary (ORC) efficiency vs resource temperature.

Efficiency is modelled as a temperature-dependent fraction of the sensible
heat above the reject temperature.  Flash plants win at high temperature;
binary ORC plants keep working on cooler resources where flashing is
impractical.  ``auto`` picks whichever converts better at the current
reservoir temperature, so a cooling field can be seen crossing over.
"""

from __future__ import annotations

from .config import PlantConfig

FLASH_MIN_TEMPERATURE_C = 150.0


def flash_efficiency(temperature_c: float) -> float:
    if temperature_c < FLASH_MIN_TEMPERATURE_C:
        return 0.0
    return min(0.08 + 0.00035 * (temperature_c - 180.0), 0.18)


def orc_efficiency(temperature_c: float) -> float:
    if temperature_c < 80.0:
        return 0.0
    return min(0.04 + 0.00030 * (temperature_c - 100.0), 0.14)


def efficiency(temperature_c: float, plant: PlantConfig) -> float:
    if plant.plant_type == "flash":
        return flash_efficiency(temperature_c)
    if plant.plant_type == "orc":
        return orc_efficiency(temperature_c)
    return max(flash_efficiency(temperature_c), orc_efficiency(temperature_c))


def active_cycle(temperature_c: float, plant: PlantConfig) -> str:
    if plant.plant_type != "auto":
        return plant.plant_type
    return "flash" if flash_efficiency(temperature_c) >= orc_efficiency(temperature_c) else "orc"


def power_mw(mass_rate_kg_s: float, temperature_c: float, plant: PlantConfig,
             fluid_heat_capacity_j_kg_k: float = 4180.0) -> float:
    """Electric power from produced brine at reservoir temperature."""
    usable_dt = max(temperature_c - plant.reject_temperature_c, 0.0)
    thermal_w = mass_rate_kg_s * fluid_heat_capacity_j_kg_k * usable_dt
    return thermal_w * efficiency(temperature_c, plant) / 1.0e6
