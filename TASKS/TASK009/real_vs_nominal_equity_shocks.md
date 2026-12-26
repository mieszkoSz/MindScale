# TASK009 — Are real-yield shocks more informative than nominal-yield shocks?

## Result

The comparison is **not estimable from the files in `TASKS`**. Treasury/TIPS yields permit construction of real-yield and breakeven-inflation shocks, but the folder contains no equity or sector returns, valuation multiples, earnings expectations, or market returns. The company file contains 1 ticker(s) and 0 market-cap observations.

Equity/valuation candidate files: none.

## Model specification once equity data are supplied

Use the identity `Δ nominal yield = Δ real yield + Δ breakeven` to avoid treating highly collinear nominal, real, and inflation components as unrelated shocks. Estimate and compare:

`R_equity,t = α + β_r Δy_real,t + β_be Δbreakeven_t + β_mkt R_market,t + β_credit Δcredit_t + ε_t`

Compare a real-rate-only model, nominal-yield-only model, and joint real/breakeven model with HAC inference and rolling out-of-sample loss. Check condition numbers and coefficient stability. Incremental predictive value is not proof that a yield component causes equity valuation changes.

## Conclusion and required data

No conclusion about relative equity-valuation information follows from Treasury yields alone. Provide broad and sector equity total returns, market capitalization or valuation multiples, earnings expectations, and factor/credit controls before estimating incremental explanatory or predictive power.
