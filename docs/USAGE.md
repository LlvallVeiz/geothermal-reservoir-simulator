# Usage

Requires Python 3.10+, numpy and matplotlib.

```bash
pip install -r requirements.txt
export PYTHONPATH=src          # or: pip install -e .
```

## Commands

```bash
# One built-in scenario, with CSV/JSON output
python3 -m geothermal_reservoir_simulator run --scenario baseline --out out/

# All four scenarios + Markdown comparison report
python3 -m geothermal_reservoir_simulator compare --out out/

# Your own field: copy an example and edit the numbers
python3 -m geothermal_reservoir_simulator run --config examples/baseline.json --out out/

# Sensitivity: permeability / volume / initial temperature
python3 -m geothermal_reservoir_simulator sensitivity

# Analytic validation checks (exact-answer cases)
python3 -m geothermal_reservoir_simulator validate

# Regenerate the README preview figure from a real run
python3 scripts/make_preview.py

# Full demo table + outputs
python3 scripts/run_demo.py out/
```

## Scenario JSON

Every field is optional; omitted values fall back to the defaults in
`config.py`. A minimal custom scenario:

```json
{
  "name": "my-field",
  "years": 25,
  "reservoir": {"initial_temperature_c": 260.0, "volume_m3": 2.0e9},
  "wells": {"production_wells": 8, "target_rate_kg_s": 320.0,
            "reinjection_fraction": 0.85,
            "makeup_wells": [{"year": 6, "wells": 2}, {"year": 12, "wells": 2}]}
}
```

See `examples/` for the four built-in scenarios written out in full.

## As a library

```python
from geothermal_reservoir_simulator import get_scenario, simulate, compute_economics

cfg = get_scenario("make-up-wells")
result = simulate(cfg)
print(result.summary())
print(compute_economics(result, cfg).lcoe_usd_per_mwh)
```

## Tests

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```
