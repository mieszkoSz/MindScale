# UST10Y and 10-year breakeven inflation correlation

## Data and variable

The nominal 10-year Treasury yield is from `UST10Y.csv`. The 10-year TIPS 
real yield is from `TIPS10Y.csv`. The T10YIE-style proxy is computed on 
matched dates as:

`T10YIE proxy = UST10Y - TIPS10Y`.

This is an inflation-compensation proxy, not a guarantee that it equals the 
published FRED T10YIE series. It is not exactly a pure inflation expectation 
because TIPS liquidity and inflation-risk premia can affect the spread.

## Regression results

For each specification:

`UST10Y = intercept + beta * T10YIE_proxy + error`.

A positive beta and p < 0.05 in the daily-change specification indicate 
same-direction short-run co-movement. P-values use Newey-West HAC standard 
errors; sklearn `LinearRegression` supplies the point estimates and R-squared.

| Model | N | Beta | HAC p-value | 95% CI | Pearson r | R-squared |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| Daily levels | 1264 | -2.35542 | 9.968e-15 | [-2.95190, -1.75894] | -0.45635 | 0.20825 |
| Daily changes | 1263 | 0.85097 | 6.883e-22 | [0.67751, 1.02443] | 0.42646 | 0.18187 |
| Month-end levels | 61 | -2.68232 | 1.026e-03 | [-4.28348, -1.08115] | -0.51072 | 0.26084 |
| Month-end changes | 60 | 0.75801 | 9.621e-02 | [-0.13508, 1.65109] | 0.34451 | 0.11869 |

## Interpretation

The daily-change result is the recommended test for a contemporaneous 
correlation. Level regressions can be affected by shared trend/nonstationarity 
and are interpreted only as long-run descriptive associations. The ADF p-values 
for levels and changes are included in the CSV to make the stationarity issue 
explicit.

This model establishes statistical correlation only. It does not prove that 
breakeven inflation causes UST10Y, that UST10Y causes breakeven inflation, or 
that either relationship is causal.

## Files

- `breakeven_correlation_results.csv`: full coefficients and diagnostics.
- `ust10y_tips10y_breakeven_daily.csv`: matched daily observations.
- `ust10y_tips10y_breakeven_monthly.csv`: month-end observations.
