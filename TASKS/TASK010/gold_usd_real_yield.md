# TASK010 — Real yields, gold, and the U.S. dollar

## Data and design

Monthly gold/USD and U.S. Dollar Index futures prices are aligned with month-end 10Y and 30Y TIPS and Treasury yields. Returns are 100 × monthly log price changes. `UST − TIPS` is used as a breakeven-inflation **proxy**, not a pure expected-inflation series (it also contains inflation-risk and liquidity premia).

For each asset, estimate a multivariate monthly return regression on contemporaneous and one-month-lagged changes in 10Y real yields and the 10Y breakeven proxy. HAC standard errors use three monthly lags. Return averages are also shown conditional on whether the 10Y real yield rose or fell. This is observational, not causal.

Aligned price/yield returns run from 2021-12 through 2026-12; each regression uses 59 observations.

## Regression results

| Asset return | Predictor | β | HAC 95% CI | p-value | R² | N |
|---|---|---:|---:|---:|---:|---:|
| gold_return_pct | real10_change_pp | -7.299 | [-10.928, -3.670] | <0.001 | 0.198 | 59 |
| gold_return_pct | breakeven10_proxy_change_pp | 1.602 | [-7.205, 10.410] | 0.717 | 0.198 | 59 |
| gold_return_pct | lag1_real10_change_pp | -0.804 | [-4.368, 2.761] | 0.653 | 0.198 | 59 |
| gold_return_pct | lag1_breakeven10_proxy_change_pp | 9.016 | [3.250, 14.782] | 0.003 | 0.198 | 59 |
| dxy_return_pct | real10_change_pp | 4.680 | [3.588, 5.772] | <0.001 | 0.382 | 59 |
| dxy_return_pct | breakeven10_proxy_change_pp | 3.302 | [0.311, 6.292] | 0.031 | 0.382 | 59 |
| dxy_return_pct | lag1_real10_change_pp | -0.123 | [-1.277, 1.031] | 0.832 | 0.382 | 59 |
| dxy_return_pct | lag1_breakeven10_proxy_change_pp | -1.228 | [-3.950, 1.494] | 0.370 | 0.382 | 59 |

## Return by real-yield direction

### Gold

| Real-yield regime | Months | Mean monthly return (%) | Median (%) |
|---|---:|---:|---:|
| 10Y real yield fell | 27 | 3.982 | 5.065 |
| 10Y real yield rose | 32 | -1.155 | -1.075 |

### Dollar index

| Real-yield regime | Months | Mean monthly return (%) | Median (%) |
|---|---:|---:|---:|
| 10Y real yield fell | 27 | -1.057 | -1.091 |
| 10Y real yield rose | 32 | 1.177 | 1.856 |

## Answer

The contemporaneous 10Y real-yield coefficients are -7.299 (p < 0.001) for gold and 4.680 (p < 0.001) for the dollar index. On this sample, the data do show a statistically reliable conditional relationship after including breakeven changes and one-month lags.

These are monthly associations from 72-or-fewer price observations, not structural FX or gold models. The DXY is an index futures price, not a bilateral exchange rate. The analysis does not observe foreign real rates, swap curves, carry, central-bank demand, or geopolitical risk. A USD real-rate coefficient alone therefore cannot identify the full interest-rate-parity channel.

## Reproduction

Run `python gold_usd_real_yield.py`. Outputs: `gold_usd_yield_monthly.csv` and `gold_usd_yield_regressions.csv`.
