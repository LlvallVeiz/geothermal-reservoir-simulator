# Research notes and references

This simulator is a screening-level lumped-parameter model. It deliberately
implements, from first principles, the classical building blocks below rather
than wrapping an existing reservoir simulator, so every assumption is visible
in the code and testable against analytic cases.

## Lumped-parameter reservoir modelling

Treating the reservoir as one (or a few) well-mixed tanks with a storage
coefficient and a recharge term is the standard first model for pressure
response in geothermal fields, used for decades to history-match water-level
and pressure data before committing to a full 3-D numerical model
(TOUGH2-class). This project uses a single tank with coupled mass and energy
balances; the natural extension is a multi-tank network.

- Axelsson, G., Björnsson, G. & Quijano, J. E. (2005). "Reliability of
  lumped parameter modeling of pressure changes in geothermal reservoirs."
  *Proceedings of the World Geothermal Congress 2005*, Antalya, Turkey.
- Grant, M. A. & Bixley, P. F. (2011). *Geothermal Reservoir Engineering*
  (2nd ed.). Academic Press (Elsevier). — reservoir physics, recharge,
  reinjection and thermal breakthrough background.
  https://www.elsevier.com/books/geothermal-reservoir-engineering/grant/978-0-12-383880-3

## Well decline

Production capacity of each well cohort follows the Arps decline family
(exponential / hyperbolic / harmonic). Arps decline was developed for oil
wells but is routinely used for geothermal well screening and make-up well
planning when only a decline rate and exponent can be estimated.

- Arps, J. J. (1945). "Analysis of decline curves." *Transactions of the
  AIME*, 160, 228–247. https://doi.org/10.2118/945228-G

## Power conversion

Flash vs binary (ORC) plant choice and efficiency as a function of resource
temperature follow the ranges in DiPippo: single/double flash for
high-temperature resources, binary cycles for moderate temperatures, with
net efficiencies roughly in the 5–18% band depending on temperature and
cooling. The model uses a simple temperature-dependent efficiency curve
capped in that band instead of a full steam-table cycle calculation.

- DiPippo, R. (2016). *Geothermal Power Plants: Principles, Applications,
  Case Studies and Environmental Impact* (4th ed.). Butterworth-Heinemann
  (Elsevier). https://www.elsevier.com/books/geothermal-power-plants/dipippo/978-0-08-100337-4

## Resource and economics context

- Tester, J. W. et al. (2006). *The Future of Geothermal Energy: Impact of
  Enhanced Geothermal Systems (EGS) on the United States in the 21st
  Century*. Massachusetts Institute of Technology. — resource scale,
  drilling-cost share of CAPEX, and why make-up wells dominate field
  economics over a 30-year life.

## What this model is not

- Not a 3-D multiphase simulator: no spatial pressure/temperature fields, no
  boiling front, no fracture network, no chemistry/scaling.
- Thermal breakthrough is a retarded swept-volume ramp, not a resolved
  cold-front calculation; it captures the timing trade-off of reinjection,
  not its geometry.
- Economics are screening-level LCOE (CAPEX + discounted OPEX over
  discounted energy), without taxes, royalties or financing structure.

Those limits are the point: the model runs in milliseconds, every parameter
has a physical meaning, and the four analytic validation checks
(`validate` subcommand) pin down the cases with known exact answers.
