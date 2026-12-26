# TASK005 — Can the real yield-curve slope predict future growth?

## Research question and data

This task tests whether real TIPS curve slopes predict future economic growth, using the quarterly `USGDP.csv` series as the primary outcome. Its units identify it as **nominal GDP** in billions of dollars at a seasonally adjusted annual rate. The target is annualized quarter-over-quarter nominal GDP growth, `400 × Δlog(GDP)`. Nonfarm business productivity growth (`OPHNFB`) is retained as a secondary structural-growth proxy.

Daily real and nominal yields are sampled at the last observation in each quarter. Predictors measured in quarter `t` forecast nominal GDP growth in quarter `t+1`. Slopes are `30Y-5Y`, `30Y-10Y`, and `10Y-5Y`; nominal Treasury `30Y-5Y` is a benchmark. Nominal GDP growth combines real output growth and price inflation, so this result is not a test of real-GDP growth alone. This is not real-time vintage validation; GDP revisions and publication-lag vintages are unavailable.

Nominal-GDP models use 18 aligned predictor/target quarters and 6 expanding-window held-out quarters. The productivity robustness models use 18 quarters and 6 held-out quarters. Forecasts begin after 12 training observations.

## Model

For each outcome and slope, fit `growth_(t+1) = α + β × slope_t + ε_(t+1)`. Report HAC (one-quarter lag) inference and expanding-window out-of-sample RMSE/R² versus a training-mean baseline and a prior-growth baseline. These small-sample regressions test association/predictive value; they do not identify causal growth effects.

## Results

| Outcome | Predictor | N | β | HAC 95% CI | p | R² | OOS RMSE | Mean baseline RMSE | AR(1) baseline RMSE | OOS R² vs mean |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Nominal GDP growth | real_slope_30_5 | 18 | 0.315 | [-1.215, 1.846] | 0.668 | 0.009 | 1.621 | 1.455 | 2.447 | -0.241 |
| Nominal GDP growth | real_slope_30_10 | 18 | 0.616 | [-2.824, 4.055] | 0.709 | 0.007 | 1.739 | 1.455 | 2.447 | -0.429 |
| Nominal GDP growth | real_slope_10_5 | 18 | 0.591 | [-2.103, 3.285] | 0.648 | 0.011 | 1.557 | 1.455 | 2.447 | -0.145 |
| Nominal GDP growth | nominal_slope_30_5 | 18 | -0.680 | [-2.259, 0.899] | 0.375 | 0.034 | 2.393 | 1.455 | 2.447 | -1.705 |
| Productivity growth (secondary) | real_slope_30_5 | 18 | -0.917 | [-2.728, 0.894] | 0.299 | 0.052 | 3.370 | 1.770 | 2.432 | -2.626 |
| Productivity growth (secondary) | real_slope_30_10 | 18 | -1.390 | [-5.062, 2.282] | 0.434 | 0.025 | 3.184 | 1.770 | 2.432 | -2.235 |
| Productivity growth (secondary) | real_slope_10_5 | 18 | -1.979 | [-5.369, 1.412] | 0.234 | 0.077 | 3.343 | 1.770 | 2.432 | -2.567 |
| Productivity growth (secondary) | nominal_slope_30_5 | 18 | 0.347 | [-1.964, 2.658] | 0.754 | 0.006 | 2.158 | 1.770 | 2.432 | -0.487 |

## Answer

The 30Y-5Y slope does not beat the expanding historical-mean forecast for nominal GDP growth on RMSE. This short sample therefore provides no reliable out-of-sample evidence that the real slope predicts nominal GDP growth.

The nominal-GDP outcome may reflect inflation compensation as well as real activity; a positive association would not show that the real curve predicts real growth specifically. The sample and six-quarter test window are short, and the slope variants are correlated and tested separately. The productivity regressions provide a secondary comparison but do not replace vintage-based real-GDP, industrial-production, employment, or recession forecasting tests.

## Reproduction

Run `python real_curve_growth_predictability.py`. It writes `real_curve_growth_quarterly.csv`, `predictive_growth_results.csv`, and `predictive_growth_forecasts.csv`.
