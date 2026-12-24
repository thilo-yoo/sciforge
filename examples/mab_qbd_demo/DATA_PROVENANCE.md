# Data provenance - `sciforge demo`

## What this data set is
The response column `HMW_pct` in `mab_qbd_bbd_15runs.csv` is **synthetic**. It is
generated in `src/sciforge/cli.py` (`cmd_demo`) by evaluating a hard-coded
second-order polynomial in the three coded factors and adding Gaussian noise:

    hmw = 1.12 + 0.45*x1 + 0.62*x2 - 0.78*x3
          + 0.54*(x1*x2) - 0.31*(x2*x3)
          + 0.95*x1**2 + 0.42*x2**2 + 0.68*x3**2
          + N(0, 0.045)          # numpy default_rng(42)

The factor settings themselves (the 15-run Box-Behnken matrix) are real in the
sense that `generate_bbd` produces a standard BBD; only the measured response is
invented.

## What it is for
Verifying that the DoE matrix generator, the RSM/ANOVA solver, the figure suite
and the report writer run end to end and return self-consistent numbers. Because
the true coefficients are known, the demo doubles as a regression check: the
fitted estimates should recover them to within the injected noise.

## What it is NOT
- Not a wet-lab result. No protein, no SEC-HPLC, no instrument.
- Not the author's coursework/Co-op QbD study. That project used its own factor
  ranges and its own in-silico calibrated response, analysed in JMP; its numbers
  are not reproduced here and the two must not be conflated.
- Not evidence that any particular pH / NaCl / PS80 setting reduces aggregation.

## Why the fit looks near-perfect
R^2 is ~0.9997 by construction: the data are drawn from exactly the quadratic
model that is then fitted, with small noise. A comparable R^2 on real
formulation data would be surprising and should be treated as suspect.
