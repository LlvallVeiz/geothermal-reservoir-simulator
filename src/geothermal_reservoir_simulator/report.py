"""Markdown comparison report for a set of scenarios."""

from __future__ import annotations

from pathlib import Path

from .economics import EconomicsResult
from .simulation import SimulationResult


def markdown_report(results: dict[str, SimulationResult],
                    economics: dict[str, EconomicsResult]) -> str:
    lines = [
        "# Geothermal Reservoir Scenario Comparison",
        "",
        "Lumped-parameter (single-tank) mass + energy balance model. "
        "Screening-level results: see `docs/MODEL.md` for equations and limits.",
        "",
        "| Scenario | Power yr 0 (MW) | Power final (MW) | Pressure final (MPa) | "
        "Temperature final (degC) | Gross energy (GWh) | LCOE (USD/MWh) |",
        "|---|---|---|---|---|---|---|",
    ]
    for name, result in results.items():
        s = result.summary()
        lines.append(
            f"| {name} | {s['initial_power_mw']:.1f} | {s['final_power_mw']:.1f} | "
            f"{s['final_pressure_mpa']:.2f} | {s['final_temperature_c']:.1f} | "
            f"{s['gross_energy_gwh']:.0f} | {economics[name].lcoe_usd_per_mwh:.1f} |"
        )
    lines += ["", "## Reading the trade-offs", ""]
    if "high-reinjection" in results and "baseline" in results:
        lines.append(
            "- Higher reinjection supports pressure but brings the cold front "
            "to the producers sooner: watch final temperature, not just pressure.")
    if "aggressive-production" in results:
        lines.append(
            "- Aggressive production buys early megawatts with drawdown; the "
            "productivity-index limit eventually throttles the wells.")
    if "make-up-wells" in results:
        lines.append(
            "- Make-up wells offset Arps decline at extra drilling cost, which "
            "shows up in LCOE rather than in the power curve alone.")
    lines.append("")
    return "\n".join(lines)


def write_report(results: dict[str, SimulationResult],
                 economics: dict[str, EconomicsResult], path: str | Path) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(markdown_report(results, economics), encoding="utf-8")
    return path
