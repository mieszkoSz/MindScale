# TASK002 — Treasury duration supply and DFII30

## Research question

**How sensitive is the 30-year real Treasury yield to Treasury duration issuance?**

## Result

This effect is **not estimable from the files currently in `TASKS`**. The folder contains Treasury and TIPS yield knots, but no auction announcement/result dates, maturity-level issuance, buyback data, net duration supply, or investor holdings. Yield movements alone cannot identify an issuance effect: monetary, inflation, growth, and risk-premium shocks move yields at the same time.

Available 30Y yield data overlap on 1262 daily dates (2021-12-01 to 2026-12-18). Over this overlap, the 30Y Treasury yield changed by 3.600 percentage points and the 30Y TIPS yield changed by 3.720 percentage points. These are descriptive market moves, not an estimate of a duration-supply coefficient.

## Model specification required

A suitable next step is an auction event study or local projection. For example, regress changes in 30Y real yields over pre-specified announcement windows on the unexpected component of auctioned duration, controlling for CPI/employment/FOMC surprises and market liquidity. A maturity-weighted supply measure should distinguish announced supply from market-expected supply. Use placebo dates, other tenors, and alternative windows as robustness checks.

Essential missing inputs:

- Treasury auction announcements and results
- issuance by maturity / net duration supply
- buybacks and maturity schedules
- investor holdings or demand
- dated macro and monetary-policy announcement controls

## Conclusion

No claim that issuance raises or lowers DFII30 is supported by the available yield-only data. Supplying auction/supply and announcement-control data is necessary before estimating the requested sensitivity. The descriptive observations are saved in `duration_supply_yields.csv`.
