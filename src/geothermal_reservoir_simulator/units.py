"""Unit constants and small conversion helpers.

The model integrates in SI units (Pa, kg, s, J) and reports pressure in MPa
and time in years, which are the units reservoir engineers usually plot.
"""

SECONDS_PER_YEAR = 365.25 * 24 * 3600
HOURS_PER_YEAR = 365.25 * 24
PA_PER_MPA = 1.0e6


def mpa_to_pa(value_mpa: float) -> float:
    return value_mpa * PA_PER_MPA


def pa_to_mpa(value_pa: float) -> float:
    return value_pa / PA_PER_MPA


def years_to_seconds(years: float) -> float:
    return years * SECONDS_PER_YEAR
