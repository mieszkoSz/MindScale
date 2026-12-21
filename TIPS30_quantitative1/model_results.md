# Model and stationarity results

Simple returns are month-over-month percentage changes. Model 3 uses the simple return of `IMPPR - CPI YoY` (rates and inflation in percentage points); Model 4 uses the simple return of `THREEFYTP10`.

Linear models are fitted with sklearn `LinearRegression`. Slope p-values are two-sided OLS t-tests with Newey-West HAC standard errors (automatic bandwidth) from the same sample. ADF tests use AIC-selected lag lengths; their null is a unit root, so p < 0.05 is evidence of stationarity.

## Linear regression fits

| model | n | intercept | slope | slope_p_value | r_squared |
| --- | --- | --- | --- | --- | --- |
| TIPS30Y return ~ TIPPRICE_PROXY return | 119 | -0.121555 | 8.44082 | 0.542952 | 0.00863213 |
| TIPPRICE_PROXY return ~ TIPS30Y return | 119 | -0.000322823 | 0.00102266 | 0.255187 | 0.00863213 |
| TIPS30Y return ~ real IMPPR return | 103 | -0.140041 | -0.0111496 | 0.600471 | 0.000133406 |
| TIPS30Y return ~ THREEFYTP10 return | 119 | -0.122655 | -0.0221668 | 0.602069 | 0.000472648 |

## ADF stationarity tests

| model | role | variable | adf_statistic | p_value | lags | observations | critical_value_5pct | stationary_at_5pct |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TIPS30Y return ~ TIPPRICE_PROXY return | Dependent var | TIPS30Y_return | -10.9464 | 9.02486e-20 | 0 | 118 | -2.88636 | True |
| TIPS30Y return ~ TIPPRICE_PROXY return | Independent var | TIPPRICE_PROXY_return | -11.1513 | 2.93958e-20 | 0 | 118 | -2.88636 | True |
| TIPPRICE_PROXY return ~ TIPS30Y return | Dependent var | TIPPRICE_PROXY_return | -11.1513 | 2.93958e-20 | 0 | 118 | -2.88636 | True |
| TIPPRICE_PROXY return ~ TIPS30Y return | Independent var | TIPS30Y_return | -10.9464 | 9.02486e-20 | 0 | 118 | -2.88636 | True |
| TIPS30Y return ~ real IMPPR return | Dependent var | TIPS30Y_return | -10.1727 | 7.02163e-18 | 0 | 102 | -2.89032 | True |
| TIPS30Y return ~ real IMPPR return | Independent var | IMPPR_real_return | -10.3923 | 2.00638e-18 | 0 | 102 | -2.89032 | True |
| TIPS30Y return ~ THREEFYTP10 return | Dependent var | TIPS30Y_return | -10.9464 | 9.02486e-20 | 0 | 118 | -2.88636 | True |
| TIPS30Y return ~ THREEFYTP10 return | Independent var | THREEFYTP10_return | -8.08861 | 1.39778e-12 | 3 | 115 | -2.88702 | True |

## ARIMA by regime

A statistically significant natural mean-reverting level requires d=0, stationary AR roots, ADF p < 0.05, and a constant-term p < 0.05 (test of the implied long-run level against zero).

| start | end | months | ARIMA | AIC | ADF_p | estimated_long_run_mean | mean_level_p_value | significant_mean_reversion |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2016-12 | 2019-12 | 37 | (0, 1, 0) | -49.133 | 0.00137721 | NA | NA | False |
| 2020-01 | 2022-07 | 31 | (0, 1, 1) | -18.4148 | 0.348762 | NA | NA | False |
| 2022-08 | 2024-11 | 28 | (0, 1, 0) | -0.360644 | 0.593228 | NA | NA | False |
| 2024-12 | 2026-11 | 24 | (1, 1, 0) | -19.3009 | 0.948278 | NA | NA | False |

