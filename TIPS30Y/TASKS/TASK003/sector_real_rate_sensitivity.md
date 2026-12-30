# TASK003 — Conditional real-rate sensitivity by equity sector

## Research question

**Which equity industries exhibit the greatest conditional sensitivity to real-rate shocks?**

## Result

The requested sector-return model is **not estimable from the data currently in `TASKS`**. There are no sector or industry total-return series, broad-equity returns, or earnings/cash-flow data. `financial-dataset.csv` contains 40 quarterly rows but only 1 distinct ticker(s); its sector label is not a sector portfolio return series.

Candidate files with a sector/equity/return name were found: none.

Available company-sector coverage (not sector return evidence):

| Companies | Sector |
|---:|---|
| 1 | Manufacturing |

## Model to run when return data are supplied

Estimate sector-specific monthly factor regressions:

`R_sector,t = α + β_real Δy_real,t + β_BE Δbreakeven_t + β_mkt R_market,t + β_credit Δcredit_spread_t + ε_t`

Use HAC errors, rolling coefficients, and pre-defined growth, inflation, and liquidity-regime interactions. Compare sector betas to the broad market and report confidence intervals; do not equate a yield beta with a causal industry effect. The necessary return series are absent, so this module does not emit invented betas or rankings.

## Conclusion and required data

No industry can be credibly ranked by real-rate sensitivity with a single company's accounting history. Provide monthly total returns by sector/industry, a broad-market return, inflation-compensation changes, credit spreads, and earnings or cash-flow controls to estimate the requested conditional model.
