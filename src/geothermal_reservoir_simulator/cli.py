"""Command-line interface.

Examples:
    python -m geothermal_reservoir_simulator run --scenario baseline --out out/
    python -m geothermal_reservoir_simulator compare --out out/
    python -m geothermal_reservoir_simulator run --config examples/baseline.json
    python -m geothermal_reservoir_simulator sensitivity
    python -m geothermal_reservoir_simulator validate
    python -m geothermal_reservoir_simulator preview --out assets/preview.png
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .config import ScenarioConfig
from .economics import compute_economics
from .exporters import write_csv, write_json
from .plotting import save_preview
from .report import write_report
from .scenarios import builtin_scenarios, get_scenario
from .sensitivity import default_sensitivity
from .simulation import simulate
from .validation import run_all_validations

PREVIEW_SCENARIOS = ["baseline", "high-reinjection", "aggressive-production"]


def _load_config(args) -> ScenarioConfig:
    if getattr(args, "config", None):
        cfg = ScenarioConfig.from_json_file(args.config)
    else:
        cfg = get_scenario(args.scenario)
    if getattr(args, "years", None):
        cfg.years = args.years
    return cfg


def _print_summary(name, summary, economics) -> None:
    print(f"[{name}] power {summary['initial_power_mw']:.1f} -> "
          f"{summary['final_power_mw']:.1f} MW | pressure "
          f"{summary['initial_pressure_mpa']:.2f} -> {summary['final_pressure_mpa']:.2f} MPa | "
          f"temperature {summary['initial_temperature_c']:.0f} -> "
          f"{summary['final_temperature_c']:.1f} C | energy "
          f"{summary['gross_energy_gwh']:.0f} GWh | LCOE "
          f"{economics.lcoe_usd_per_mwh:.1f} USD/MWh")


def cmd_run(args) -> int:
    cfg = _load_config(args)
    result = simulate(cfg)
    economics = compute_economics(result, cfg)
    _print_summary(cfg.name, result.summary(), economics)
    if args.out:
        out = Path(args.out)
        write_csv(result, out / f"{cfg.name}.csv")
        write_json(result, out / f"{cfg.name}.json", economics)
        print(f"wrote {out / (cfg.name + '.csv')} and {out / (cfg.name + '.json')}")
    return 0


def cmd_compare(args) -> int:
    results, economics = {}, {}
    for name, cfg in builtin_scenarios().items():
        if args.years:
            cfg.years = args.years
        results[name] = simulate(cfg)
        economics[name] = compute_economics(results[name], cfg)
        _print_summary(name, results[name].summary(), economics[name])
    if args.out:
        out = Path(args.out)
        for name, result in results.items():
            write_csv(result, out / f"{name}.csv")
            write_json(result, out / f"{name}.json", economics[name])
        write_report(results, economics, out / "report.md")
        print(f"wrote CSV/JSON per scenario and {out / 'report.md'}")
    return 0


def cmd_sensitivity(args) -> int:
    base = _load_config(args)
    table = default_sensitivity(base)
    for parameter, rows in table.items():
        print(f"\n{parameter}")
        for row in rows:
            print(f"  {row['value']:>7g}: final P {row['final_pressure_mpa']:.2f} MPa, "
                  f"final T {row['final_temperature_c']:.1f} C, final power "
                  f"{row['final_power_mw']:.1f} MW, LCOE {row['lcoe_usd_per_mwh']:.1f} USD/MWh")
    if args.out:
        Path(args.out).write_text(json.dumps(table, indent=2), encoding="utf-8")
        print(f"\nwrote {args.out}")
    return 0


def cmd_validate(args) -> int:
    checks = run_all_validations()
    for check in checks:
        status = "PASS" if check["passed"] else "FAIL"
        details = ", ".join(f"{k}={v:.3g}" for k, v in check.items()
                            if isinstance(v, float))
        print(f"{status}  {check['check']}  ({details})")
    return 0 if all(c["passed"] for c in checks) else 1


def cmd_preview(args) -> int:
    results = {name: simulate(get_scenario(name)) for name in PREVIEW_SCENARIOS}
    path = save_preview(results, args.out)
    print(f"wrote {path}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="geothermal-reservoir-simulator",
        description="Lumped-parameter geothermal reservoir simulator "
                    "(mass + energy balance, Arps decline, reinjection, LCOE).")
    sub = parser.add_subparsers(dest="command", required=True)

    def add_scenario_args(p):
        p.add_argument("--scenario", default="baseline",
                       choices=sorted(builtin_scenarios()))
        p.add_argument("--config", help="path to a scenario JSON file")
        p.add_argument("--years", type=float, help="override simulation horizon")

    p_run = sub.add_parser("run", help="run one scenario")
    add_scenario_args(p_run)
    p_run.add_argument("--out", help="directory for CSV/JSON output")
    p_run.set_defaults(func=cmd_run)

    p_cmp = sub.add_parser("compare", help="run all built-in scenarios")
    p_cmp.add_argument("--years", type=float)
    p_cmp.add_argument("--out", help="directory for CSV/JSON/report output")
    p_cmp.set_defaults(func=cmd_compare)

    p_sens = sub.add_parser("sensitivity", help="one-at-a-time sensitivity sweep")
    add_scenario_args(p_sens)
    p_sens.add_argument("--out", help="write the sweep table as JSON to this path")
    p_sens.set_defaults(func=cmd_sensitivity)

    p_val = sub.add_parser("validate", help="run analytic validation checks")
    p_val.set_defaults(func=cmd_validate)

    p_prev = sub.add_parser("preview", help="render the 3-panel comparison figure")
    p_prev.add_argument("--out", default="assets/preview.png")
    p_prev.set_defaults(func=cmd_preview)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
