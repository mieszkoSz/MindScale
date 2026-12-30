# Nelson-Siegel Treasury and TIPS Curve Methodology

## Purpose

`nelson_siegel_curves.py` builds daily smooth U.S. Treasury and TIPS yield
curves from the available knot maturities. It estimates the missing TIPS
short end from the Treasury curve and a fitted TIPS-minus-Treasury shift.

## Input data

- Treasury knots: `UST1Y.csv`, `UST5Y.csv`, `UST7Y.csv`, `UST10Y.csv`, and
  `UST30Y.csv`.
- TIPS knots: `TIPS5Y.csv`, `TIPS7Y.csv`, `TIPS10Y.csv`, and `TIPS30Y.csv`.
- Inputs are daily CSV series with `period` and `value` columns; yields are
  treated as percentage points.
- The calculation uses dates shared by every required series. With the
  current inputs, the common sample is 1,262 dates from 2021-12-01 through
  2026-12-18.

## Nelson-Siegel curve

For maturity `m` in years, the fitted yield is

`y(m) = β0 + β1 [(1 - exp(-m/τ)) / (m/τ)]`
`       + β2 {[(1 - exp(-m/τ)) / (m/τ)] - exp(-m/τ)}`

`β0`, `β1`, and `β2` are the level, slope, and curvature coefficients;
`τ > 0` controls the maturity at which curvature peaks.

For each curve family, one `τ` is selected by minimizing pooled squared
in-sample residuals across the shared history. For each date, the three beta
coefficients are then fitted by linear least squares at that curve's observed
knots. A common, history-calibrated `τ` avoids the unstable daily decay
parameter estimates that can result from fitting four or five points with
four parameters on every date.

The Treasury curve is fitted to 1Y, 5Y, 7Y, 10Y, and 30Y. The incomplete
TIPS curve is fitted to 5Y, 7Y, 10Y, and 30Y. Both are evaluated on a
quarter-year maturity grid from 1Y through 50Y.

## TIPS short-end completion

1. Evaluate the fitted Treasury and TIPS curves at the observed TIPS knot
   maturities 5Y, 7Y, 10Y, and 30Y.
2. At those knots, calculate the fitted spread as
   `TIPS yield - Treasury yield`.
3. Fit a third Nelson-Siegel curve to these spreads and extrapolate it down
   from 5Y to 1Y.
4. Add the spread curve to the fitted Treasury curve to estimate TIPS yields
   for maturities from 1Y through 5Y.
5. Anchor the spread-curve level at 5Y so the completed short end exactly
   meets the incomplete TIPS Nelson-Siegel curve at the 5Y join.
6. Use the incomplete TIPS Nelson-Siegel curve above 5Y, including its
   extrapolation through 50Y.

The result is one completed TIPS curve with a continuous 5Y join. The shift
curve is model-based—not a separately observed market breakeven curve—and
its 1Y value is an extrapolation because the input TIPS series has no 1Y
observation.

## Outputs

Running `python nelson_siegel_curves.py` writes:

- `NelsonSiegelCurves.csv`: long-format daily yields on the quarter-year grid,
  including fitted Treasury yields, the direct incomplete-TIPS NS curve,
  the fitted TIPS-minus-Treasury shift, the completed TIPS curve, and the
  method used for each completed-curve segment.
- `NelsonSiegelDiagnostics.csv`: selected `τ` and `λ = 1/τ`, date coverage,
  knot counts, fit RMSE, output grid, and 5Y join error.

Each row in the curve file is one date/maturity pair. The yields are in
percentage points, not decimal fractions.

## Interpretation and limitations

- These are smooth interpolations/extrapolations of par-yield observations,
  not discount-factor or arbitrage-free zero-coupon curves.
- The 1Y-to-5Y TIPS values depend on the fitted Treasury curve and a spread
  estimated from 5Y-and-longer knots; they are not direct TIPS observations.
- The 30Y-to-50Y section is a Nelson-Siegel extrapolation, not observed
  market data. Use it cautiously.
- A single global `τ` per curve family improves day-to-day stability, but
  assumes the factor decay shape is stable over the sample. Diagnostics
  report pooled and average daily knot fit errors.
- The 5Y continuity adjustment makes the short and long TIPS segments join;
  it does not guarantee that the fitted TIPS curve passes exactly through
  every observed knot on every date.
- The procedure estimates a nominal-Treasury minus TIPS relationship from
  fitted yields. It should not be interpreted as a pure inflation
  expectation measure because liquidity, indexation, and term premia also
  affect TIPS yields.
