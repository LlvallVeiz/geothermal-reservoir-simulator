"""Matplotlib figures: the three-panel scenario comparison used as preview."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from .simulation import SimulationResult  # noqa: E402

LABELS = {
    "baseline": "Baseline (75% reinjection)",
    "high-reinjection": "High reinjection (95%)",
    "aggressive-production": "Aggressive production",
    "make-up-wells": "Make-up wells",
}


def comparison_figure(results: dict[str, SimulationResult]):
    """Pressure, temperature and power vs time for the given scenarios."""
    fig, axes = plt.subplots(1, 3, figsize=(13, 4.2), constrained_layout=True)
    panels = [
        ("pressure_mpa", "Reservoir pressure (MPa)"),
        ("temperature_c", "Reservoir temperature (°C)"),
        ("power_mw", "Electric power (MW)"),
    ]
    for ax, (attr, ylabel) in zip(axes, panels):
        for name, result in results.items():
            ax.plot(result.time_years, getattr(result, attr), linewidth=2,
                    label=LABELS.get(name, name))
        ax.set_xlabel("Years from start of production")
        ax.set_ylabel(ylabel)
        ax.grid(True, alpha=0.3)
    axes[0].legend(fontsize=8, loc="best")
    fig.suptitle("Lumped-parameter geothermal reservoir: 30-year scenario comparison",
                 fontsize=12)
    return fig


def save_preview(results: dict[str, SimulationResult], path: str | Path) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig = comparison_figure(results)
    fig.savefig(path, dpi=180)
    plt.close(fig)
    return path
