# Effective federal funds rate and lagged CPI/demand

This model uses separate linear regressions of core CPI month-on-month inflation and monthly S&P 500 returns on DFF at lags of 0, 1, 3, 6, 9 and 12 months.

For inflation, lagged CPI MoM relationships are statistically significant at 0, 1, 3, 6, 9, 12 month(s).

For demand, a lagged market-demand proxy relationship is statistically significant; S&P 500 returns are used only as a broad market-demand proxy because no direct demand series is present.

These positive or negative DFF coefficients describe lagged association and do not prove that policy caused inflation or demand to move.

| Dependent | DFF lag (months) | N | Beta | p-value | R-squared |
|---|---:|---:|---:|---:|---:|
| core_cpi_mom_pct | 0 | 58 | -0.0463 | 0.0000 | 0.2487 |
| sp500_return_pct | 0 | 58 | 0.9757 | 0.0000 | 0.0926 |
| core_cpi_mom_pct | 1 | 58 | -0.0470 | 0.0000 | 0.2903 |
| sp500_return_pct | 1 | 58 | 0.9407 | 0.0000 | 0.0975 |
| core_cpi_mom_pct | 3 | 56 | -0.0427 | 0.0000 | 0.2706 |
| sp500_return_pct | 3 | 56 | 0.6780 | 0.0045 | 0.0531 |
| core_cpi_mom_pct | 6 | 53 | -0.0437 | 0.0000 | 0.3204 |
| sp500_return_pct | 6 | 53 | 0.4179 | 0.1765 | 0.0222 |
| core_cpi_mom_pct | 9 | 50 | -0.0351 | 0.0000 | 0.2798 |
| sp500_return_pct | 9 | 50 | 0.1702 | 0.5623 | 0.0045 |
| core_cpi_mom_pct | 12 | 47 | -0.0269 | 0.0003 | 0.2013 |
| sp500_return_pct | 12 | 47 | 0.1901 | 0.4452 | 0.0071 |