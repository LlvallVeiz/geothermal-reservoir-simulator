# Model equations

State: reservoir pressure `P` (Pa), reservoir temperature `T` (°C), and
cumulative produced / reinjected / recharge mass and generated energy.
Integrated with classical RK4 at monthly steps (`simulation.py`).

## Mass balance → pressure

```
S dP/dt = m_reinj + m_recharge - m_prod
S = V * phi * rho_f * c_t                      [kg/Pa]
m_recharge = alpha * (P0 - P)                  [kg/s]
```

`S` is the lumped storage coefficient (bulk volume × porosity × fluid
density × total compressibility, where `c_t` is an *effective* value that
also absorbs two-phase storage). Natural recharge grows linearly with
drawdown.

## Energy balance → temperature

```
C dT/dt = m_reinj cp (T_inj,eff - T) + m_recharge cp (T0 - T) + UA (T0 - T)
C = V * [ (1-phi) rho_r c_r + phi rho_f c_f ]  [J/K]
```

Production removes fluid at `T`, so it does not directly cool what remains;
cooling comes from cold injectate once thermal breakthrough arrives, offset
by hot recharge and conductive heat inflow `UA (T0 - T)`.

## Reinjection and thermal breakthrough

Injectate is reheated along its flow path until the cooled front reaches the
producers. The breakthrough factor `B ∈ [0, 1)` ramps with cumulative
injected mass beyond a threshold set by the thermally retarded swept pore
mass:

```
M_bt = f_swept * (V phi rho_f) * (C / (V phi rho_f cp))
B = 1 - exp(-max(0, M_injected - M_bt) / (0.5 M_bt))
T_inj,eff = T - B (T - T_inj)
```

The retardation factor `C / (pore fluid heat capacity)` (≈ 8.4 with the
defaults) expresses that the thermal front moves much slower than the fluid
front because rock must also be cooled.

## Wells

Each drilling cohort's capacity follows an Arps curve
`q(t) = q_i / (1 + b Di t)^(1/b)` (exponential when `b = 0`). Actual
production is the smallest of three limits:

```
m_prod = min(target rate, Arps capacity, PI_total * (P - P_wf,min))
```

so pressure drawdown eventually throttles the field through the
productivity index even if decline capacity remains.

## Conversion and economics

```
eta_flash(T) = min(0.08 + 0.00035 (T - 180), 0.18),  T >= 150 °C else 0
eta_orc(T)   = min(0.04 + 0.00030 (T - 100), 0.14),  T >=  80 °C else 0
Power [MW]   = m_prod * cp * (T - T_reject) * eta / 1e6
LCOE = (CAPEX + NPV(OPEX + make-up wells)) / NPV(energy)
```

Plant CAPEX is sized on first-year mean power; energy uses the configured
capacity factor. Defaults: well USD 4M, plant USD 2,500/kW, fixed OPEX
1.5% of CAPEX/yr, variable OPEX USD 8/MWh, discount rate 8%.

## Default reservoir

1.5 km³ bulk volume, porosity 0.08, initial 12 MPa / 240 °C, injection at
70 °C. These are illustrative values for a medium liquid-dominated field,
not a specific site.
