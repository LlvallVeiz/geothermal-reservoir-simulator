# Geothermal Reservoir Simulator

A lumped-parameter geothermal reservoir simulator in Python: coupled mass and
energy balances for reservoir pressure and temperature over a 30-year field
life, Arps decline and productivity-index limits on production wells,
reinjection with thermal breakthrough, flash/ORC power conversion, and
screening-level LCOE economics — built to compare field development
strategies (reinjection fraction, production rate, make-up drilling) before
committing to a full 3-D numerical model.

Built by [Muhammad Rivaldy Pratama](https://github.com/LlvallVeiz) (LlvallVeiz).

![Preview](assets/preview.png)

*Pressure, temperature and power over 30 years for three operating
strategies on the same reservoir, from an actual run
(`python3 scripts/make_preview.py`).*

## Why this project

Geothermal field management is a trade-off that is easy to state and hard to
feel: reinject more and pressure holds up, but the cold front reaches the
producers sooner; produce harder and early megawatts rise while drawdown
throttles the wells through their productivity index; drill make-up wells
and decline is offset at a drilling cost that only shows up in LCOE. This
simulator makes those couplings quantitative with a transparent single-tank
model whose every parameter has a physical meaning, validated against
analytic cases with known exact answers.

## What it does

- **Reservoir model** — single-tank mass balance (storage coefficient,
  natural recharge vs drawdown) coupled to an energy balance (rock + fluid
  heat capacity, conductive heat inflow), integrated with RK4 at monthly
  steps.
- **Wells** — Arps decline per drilling cohort (exponential / hyperbolic /
  harmonic), productivity-index rate limit, scheduled make-up wells.
- **Reinjection** — configurable reinjection fraction with simplified
  thermal breakthrough: injectate is reheated until the retarded cold front
  arrives, then cools the reservoir progressively.
- **Conversion** — temperature-dependent flash and binary (ORC) efficiency;
  `auto` mode crosses over as the resource cools.
- **Scenarios** — `baseline`, `high-reinjection`, `aggressive-production`,
  `make-up-wells`, plus arbitrary scenario JSON files.
- **Sensitivity** — one-at-a-time sweeps over permeability (productivity
  index + recharge), reservoir volume and initial temperature.
- **Economics** — CAPEX (wells + plant sized on first-year power), fixed and
  variable OPEX, discounted energy and LCOE, make-up well costs included.
- **Outputs** — CLI (`run`, `compare`, `sensitivity`, `validate`,
  `preview`), CSV/JSON time series, Markdown comparison report, matplotlib
  figures.
- **Validation** — analytic checks: no-production state stays exactly
  constant, mass balance closes to machine precision, exponential Arps
  decline matches its closed form, full reinjection holds pressure while
  temperature still falls.

## Results from an actual run

Default reservoir: 1.5 km³, porosity 0.08, initially 12.0 MPa / 240 °C,
30-year horizon. Numbers below are the direct output of
`python3 scripts/run_demo.py`:

| Scenario | Power yr 0 → 30 (MW) | Final pressure (MPa) | Final temperature (°C) | Gross energy (GWh) | LCOE (USD/MWh) |
|---|---|---|---|---|---|
| baseline | 21.1 → 9.3 | 11.19 | 225.2 | 3887 | 66.0 |
| high-reinjection | 21.1 → 8.8 | 11.84 | 219.5 | 3809 | 66.4 |
| aggressive-production | 33.8 → 15.6 | 9.32 | 226.2 | 5648 | 74.3 |
| make-up-wells | 21.1 → 17.1 | 10.75 | 216.2 | 5088 | 65.5 |

Reading the trade-offs: raising reinjection from 75% to 95% holds final
pressure at 11.84 MPa instead of 11.19 MPa, but the earlier thermal
breakthrough costs 5.7 °C more cooling and slightly *less* total
energy. Aggressive production (400 kg/s target, 50% reinjection) delivers
the most energy but draws pressure down to 9.32 MPa and has the highest
LCOE. Two make-up wells every five years keep final power at 17.1
MW versus 9.3 MW for baseline and produce the lowest LCOE despite
the extra drilling — decline, not the reservoir, is what limits the baseline
field late in life.

Sensitivity (baseline, one factor at a time): halving permeability raises
LCOE to 75.7 USD/MWh (wells throttle earlier), halving reservoir
volume drops final temperature to 208.9 °C, and a 260 °C resource
instead of 240 °C cuts LCOE to 63.3 USD/MWh.

## Quick start

```bash
pip install -r requirements.txt
export PYTHONPATH=src

python3 -m geothermal_reservoir_simulator compare --out out/
python3 -m geothermal_reservoir_simulator run --scenario make-up-wells --out out/
python3 -m geothermal_reservoir_simulator run --config examples/baseline.json
python3 -m geothermal_reservoir_simulator sensitivity
python3 -m geothermal_reservoir_simulator validate
python3 scripts/run_demo.py out/
```

As a library:

```python
from geothermal_reservoir_simulator import get_scenario, simulate, compute_economics

cfg = get_scenario("make-up-wells")
result = simulate(cfg)
print(result.summary())
print(compute_economics(result, cfg).lcoe_usd_per_mwh)
```

## Project layout

```
src/geothermal_reservoir_simulator/
  config.py       typed scenario config (dataclasses, JSON I/O, validation)
  reservoir.py    lumped mass + energy balance derivatives
  simulation.py   RK4 integration, result summaries, mass-balance residual
  decline.py      Arps decline curves and analytic cumulatives
  wells.py        well cohorts, productivity-index limits
  reinjection.py  thermal breakthrough (retarded swept-volume ramp)
  conversion.py   flash / ORC efficiency vs temperature
  scenarios.py    four built-in development strategies
  sensitivity.py  permeability / volume / temperature sweeps
  economics.py    CAPEX, OPEX, discounted energy, LCOE
  validation.py   analytic exact-answer checks
  exporters.py    CSV / JSON output      report.py    Markdown report
  plotting.py     comparison figures     cli.py       command-line interface
examples/         the four scenarios as editable JSON
docs/             RESEARCH.md (references), MODEL.md (equations), USAGE.md
tests/            81 unittest tests
scripts/          run_demo.py, make_preview.py
```

## Model limits

Screening-level by design: one well-mixed tank (no spatial fields, boiling
front or fracture network), breakthrough as a retarded swept-volume ramp
rather than a resolved cold front, efficiency curves instead of steam-table
cycles, and LCOE without taxes or financing. `docs/MODEL.md` states every
equation; `docs/RESEARCH.md` maps each modelling choice to its reference
(Arps 1945 decline curves, Axelsson lumped-parameter modelling, Grant &
Bixley reservoir engineering, DiPippo power plants).

## Skills demonstrated

- **Scientific modelling** — coupled ODE system (mass + energy balance)
  derived from first principles, RK4 integration, dimensional consistency
  in SI units throughout.
- **Numerical validation** — analytic test cases (constant state, closed
  mass balance, closed-form decline), step-size convergence check.
- **Python engineering** — src-layout package, typed dataclass
  configuration with validation, argparse CLI with subcommands, clean
  module boundaries (physics / economics / I/O separated).
- **Data handling & visualisation** — numpy time series, CSV/JSON export,
  Markdown reporting, publication-style matplotlib comparison figure.
- **Testing** — 81 `unittest` tests covering config, decline, wells,
  reservoir properties, conversion, simulation, scenarios, economics,
  sensitivity, validation, exporters and the CLI.
- **Domain research** — geothermal reservoir engineering literature
  translated into model structure and parameter ranges, with limits stated
  explicitly.

## Tests

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
# Ran 81 tests ... OK
```

## License

MIT — see [LICENSE](LICENSE).
