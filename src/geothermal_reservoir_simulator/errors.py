"""Exception types for the geothermal reservoir simulator."""


class ConfigError(ValueError):
    """Raised when a scenario configuration is physically or structurally invalid."""


class SimulationError(RuntimeError):
    """Raised when integration produces a non-physical state."""
