# TASK011 — Did the 2021 DFII30 methodology change affect derived features?

## Answer

The effect of the 2021 methodology change on DFII30-derived features is **not identified by the available files**. There is one 30Y TIPS series, not a before/after pair of old- and new-method measurements or historical data vintages. No FII30 alternative series was found (0), and no methodology/vintage file was found (0).

The supplied TIPS30Y series starts 2016-12-01 and runs through 2026-12-18. It can support a descriptive pre/post-2021 comparison, but an economic regime shift cannot be distinguished from a measurement-method change with this single observed series.

## Descriptive pre/post comparison

| Period | Yield observations | Daily changes | Mean yield (%) | SD daily change (pp) | Mean absolute daily change (pp) |
|---|---:|---:|---:|---:|---:|
| Before 2021 (not a methodology counterfactual) | 1021 | 1020 | 0.659 | 0.0399 | 0.0267 |
| 2021 onward (not a methodology counterfactual) | 1491 | 1491 | 1.640 | 0.0469 | 0.0355 |

For context only, Welch's test on the pre/post mean daily change has p = 0.034; Levene's test on change variance has p < 0.001. Neither test identifies a methodology effect because the post-2021 sample also contains different macroeconomic regimes and the exact implementation date is not supplied.

TIPS5Y/7Y/10Y series begin on 2021-12-01. Their common overlap with TIPS30Y is 1262 observations, so no pre-2021 multi-tenor slope or curve-feature comparison can be constructed from these files.

## Required identification design

Obtain old-method and new-method DFII30/FII30 values on common dates, the exact methodology effective date, historical vintages, and related tenor series under both definitions. Compare level, daily change, slope, and rolling-statistic differences on the overlap; test discontinuities at the dated change while controlling for contemporaneous curve changes. Use a matched-tenor series as a placebo and quantify revisions rather than attributing an ordinary yield break to the methodology.

## Conclusion

The available data show pre/post-2021 yield behavior, not the counterfactual effect of a measurement-method change. It is therefore not possible to say whether the change materially affected DFII30-derived features or historical comparability.

## Reproduction

Run `python methodology_change_test.py`. It writes `methodology_period_summary.csv`.
