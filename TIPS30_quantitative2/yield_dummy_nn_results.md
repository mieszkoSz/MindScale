# 30-Year Yield Dummy Neural-Network Assessment

## Data and definitions

- Real and nominal yields are reduced to the last available daily observation in each calendar month. The CSV retains each original yield level and its actual observation date.
- The direction dummy is the sign of the month-to-month level change: `1` = rise, `0` = unchanged, `-1` = decrease. The first month (and any month following a data gap) is left missing.
- Model inputs are only the real-yield and nominal-yield direction dummies. No CPI/GDP values or dates are model features.
- Rising inflation is defined as an increase in year-over-year CPI inflation versus the prior month. A yield state predicts the following month's outcome.
- Slowing growth is defined as real GDP quarter-over-quarter growth falling below its prior-quarter growth rate. Quarter-end yield dummies predict the following quarter's outcome; quarterly outcomes are not repeated across three monthly observations.

## Validation

Each target uses leave-one-out cross-validation (LOOCV). Every fold fits a `StandardScaler` and a one-hidden-layer `MLPClassifier` (`hidden_layer_sizes=(6,)`, `tanh`, `lbfgs`, `alpha=1.0`) on training rows only. The strict-condition metrics are measured only on held-out rows whose yield dummies match the specified pair. The majority baseline is recomputed from each fold's training labels.

For a cautious screening indication, a strict experiment must have at least five matching observations, a two-sided Fisher exact association p-value below 0.05 versus non-matching periods, strict LOOCV accuracy above the fold-wise majority baseline, and full-sample LOOCV ROC AUC above 0.5. This conservative screening rule is not proof of causality or future performance.

## Experiment results

### 1. Rising inflation after real = 0 and nominal = 1

- Yield-state condition: real = 0, nominal = 1.
- Eligible observations: 43 total; 2 match the strict condition.
- Observed outcomes in strict condition: 0 / 2 (0.0%).
- Observed outcomes outside the condition: 13 / 41 (31.7%); two-sided Fisher exact p-value: 1.000.
- Strict-condition LOOCV: accuracy 1.000, balanced accuracy N/A, F1 0.000.
- Strict-condition majority baseline: accuracy 1.000, balanced accuracy N/A.
- All eligible rows LOOCV: accuracy 0.698, balanced accuracy 0.500, ROC AUC 0.000; majority-baseline accuracy 0.698.
- Assessment: no reliable predictive power is demonstrated for this strict yield-dummy condition.

### 2. Slowing growth after real = -1 and nominal = -1

- Yield-state condition: real = -1, nominal = -1.
- Eligible observations: 17 total; 7 match the strict condition.
- Observed outcomes in strict condition: 6 / 7 (85.7%).
- Observed outcomes outside the condition: 4 / 10 (40.0%); two-sided Fisher exact p-value: 0.134.
- Strict-condition LOOCV: accuracy 0.857, balanced accuracy 0.500, F1 0.923.
- Strict-condition majority baseline: accuracy 0.857, balanced accuracy 0.500.
- All eligible rows LOOCV: accuracy 0.353, balanced accuracy 0.300, ROC AUC 0.343; majority-baseline accuracy 0.588.
- Assessment: no reliable predictive power is demonstrated for this strict yield-dummy condition.

## Overall conclusion

For these data and the stated next-month definition, the interplay of real and nominal yield **CAN NOT reliably predict** rising inflation using the strict `(real=0, nominal=1)` pattern.
For these data and the stated next-quarter definition, the interplay of real and nominal yield **CAN NOT reliably predict** slowing growth using the strict `(real=-1, nominal=-1)` pattern.

These conclusions are limited to this short sample and these definitions. LOOCV is not chronological or external validation; the pattern-specific sample sizes and outcome counts should be considered before drawing broader conclusions.
