# TASK008 — Does real-yield repricing precede sector rotation?

## Result

The lead-lag sector-rotation question is **not estimable from the available `TASKS` data**. Daily Treasury/TIPS yields are present, but no sector index prices, sector total returns, or factor-return series were found. The company financial file has 1 ticker(s), not a cross-sector return panel.

Potential sector/equity price files: none.

## Appropriate test once data are available

Define sector excess returns relative to the broad market and test whether lagged real-yield changes improve forecasts:

`R_sector,t+1 - R_market,t+1 = α + Σ(k=0..K) β_k Δy_real,t-k + γ'X_t + ε_t`

Compare against a market/factor-only baseline using rolling out-of-sample R-squared and loss differentials. Pre-register lag windows and correct for the many sectors/lags searched. Inspect cross-correlations and regime splits as descriptive—not causal—evidence. Without sector returns, no lag or rotation claim can be tested.

## Data required

- Daily or monthly total-return indices for sectors/industries and a broad-market benchmark.
- Factor returns, inflation compensation, credit spreads, and dated macro/monetary regimes.
- Sufficient pre- and post-regime history for rolling and out-of-sample tests.

## Conclusion

Available yield data alone cannot establish whether real-yield repricing precedes sector rotation. No predictive model has been fit because the dependent return series are missing.
