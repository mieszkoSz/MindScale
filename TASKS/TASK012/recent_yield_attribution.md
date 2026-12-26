# TASK012 — What explains the 2025–2026 increase in real yields?

## Executive answer

The available `TASKS` data establish the size and maturity pattern of the real-yield repricing, but they do **not** identify a structural decomposition into expected real rates and real term premium. No term-premium/expected-rate model estimates, Treasury net-duration issuance, auction surprises, TIPS market-depth or institutional holdings data are present. The regressions below are proxy associations, not a causal event attribution.

## Observed yield changes

The table compares the last common month before 2025 with the last available observation on or after 2025-01 (2026-12). Changes are percentage points.

| Series | Change since 2024-12 |
|---|---:|
| tips5y | 0.700 pp |
| tips10y | 0.630 pp |
| tips30y | 0.740 pp |
| ust30y | 0.650 pp |
| breakeven30_proxy | -0.090 pp |
| real_slope_30_5 | 0.040 pp |

The 30Y breakeven proxy is `30Y nominal Treasury − 30Y TIPS`; it is not a pure inflation-expectations measure. The `30Y−5Y` real slope describes curve shape, not an identified term premium.

## Proxy regressions

Monthly 30Y TIPS yield changes are regressed on the concurrent 5Y TIPS yield change (a shorter-tenor repricing proxy), one-quarter-lagged annualized nonfarm-business productivity growth, and the change in monthly average Federal Reserve overnight reverse-repurchase facility take-up (`RRPONTSYD`, USD billions). A shorter 2024–2026 sensitivity model adds the available corporate credit-spread change and its one-month lag. HAC errors use three monthly lags.

This set does not contain direct expected-real-rate, fiscal duration-supply, TIPS liquidity, or investor-demand measures. The RRP series is facility take-up in dollars—not a repo interest rate and not a direct TIPS liquidity measure.

| Model | N | Predictor | β | HAC 95% CI | p |
|---|---:|---|---:|---:|---:|
| Base | 57 | change_tips5y | 0.5462 | [0.4528, 0.6396] | <0.001 |
| Base | 57 | lagged_productivity_growth_pct | -0.0011 | [-0.0155, 0.0132] | 0.875 |
| Base | 57 | change_rrp_monthly_mean_bn | -0.0001 | [-0.0004, 0.0003] | 0.778 |
| Credit sensitivity | 31 | change_tips5y | 0.5741 | [0.4451, 0.7030] | <0.001 |
| Credit sensitivity | 31 | lagged_productivity_growth_pct | 0.0049 | [-0.0171, 0.0269] | 0.649 |
| Credit sensitivity | 31 | change_rrp_monthly_mean_bn | -0.0002 | [-0.0011, 0.0006] | 0.588 |
| Credit sensitivity | 31 | change_credit_spread_pct | 0.2310 | [-0.0999, 0.5618] | 0.163 |
| Credit sensitivity | 31 | lagged_credit_spread_change | 0.2982 | [-0.0628, 0.6592] | 0.101 |

The base model has R² = 0.735 (57 observations); the credit sensitivity has R² = 0.680 (31 observations). Their small samples and proxy regressors should not be treated as a decomposition of the real yield.

## Interpretation

The maturity comparison can show whether the repricing was concentrated at the long end; the 30Y-minus-5Y slope change above is one descriptive measure. The one-quarter-lagged productivity growth term is included to test a structural growth proxy without look-ahead from the same quarter. These proxies cannot distinguish persistent productivity news from a real term-premium shock, and no available data identify fiscal supply or institutional TIPS demand.

## Conclusion and next data

The evidence supports a descriptive account of the 2025–2026 real-curve move only. It does not answer how much came from expected future real short rates versus real term premiums. A defensible decomposition requires a published affine term-structure expected-rate/term-premium series or enough zero-coupon/forward-rate inputs to estimate and compare identified models; event attribution additionally needs dated net-duration issuance, macro surprises, TIPS liquidity and investor-positioning data.

## Reproduction

Run `python recent_yield_attribution.py`. It writes `recent_yield_attribution_monthly.csv`.
