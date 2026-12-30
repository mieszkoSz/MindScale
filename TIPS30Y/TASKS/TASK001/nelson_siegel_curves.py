"""Fit Nelson-Siegel Treasury/TIPS curves and complete the TIPS short end.

Run from any directory:
    python nelson_siegel_curves.py

Outputs a daily long-format curve CSV and a fit-diagnostics CSV beside this file.
"""

from pathlib import Path
from typing import Dict, Iterable, List, Tuple

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
UST_KNOTS = (1, 5, 7, 10, 30)
TIPS_KNOTS = (5, 7, 10, 30)
GRID_MIN_YEARS = 1.0
GRID_MAX_YEARS = 50.0
GRID_STEP_YEARS = 0.25
TAU_MIN_YEARS = 0.1
TAU_MAX_YEARS = 50.0
TAU_GRID_SIZE = 500
CURVE_OUTPUT = ROOT / "NelsonSiegelCurves.csv"
DIAGNOSTICS_OUTPUT = ROOT / "NelsonSiegelDiagnostics.csv"


def load_knot_series(prefix: str, maturities: Iterable[int]) -> pd.DataFrame:
    series = []
    for maturity in maturities:
        path = ROOT / "{}{}Y.csv".format(prefix, maturity)
        if not path.exists():
            raise FileNotFoundError("Required curve input not found: {}".format(path))
        frame = pd.read_csv(path)
        if "period" not in frame or "value" not in frame:
            raise ValueError(
                "{} must contain 'period' and 'value' columns.".format(path.name)
            )
        dates = pd.to_datetime(frame["period"], errors="coerce")
        values = pd.to_numeric(frame["value"], errors="coerce")
        knot = pd.DataFrame(
            {
                "date": dates,
                "{}{}y".format(prefix.lower(), maturity): values,
            }
        ).dropna()
        if knot["date"].duplicated().any():
            raise ValueError("{} contains duplicate observation dates.".format(path.name))
        knot = knot.set_index("date").sort_index()
        series.append(knot)

    combined = pd.concat(series, axis=1, join="inner").sort_index()
    if combined.empty:
        raise ValueError("The curve inputs have no common valid observation dates.")
    if combined.isna().any().any():
        raise ValueError("The common-date curve data contain missing values.")
    return combined


def design_matrix(maturities: np.ndarray, tau: float) -> np.ndarray:
    """Return the three Nelson-Siegel factor loadings for positive tenors."""
    maturities = np.asarray(maturities, dtype=float)
    if tau <= 0 or np.any(maturities <= 0):
        raise ValueError("Nelson-Siegel tau and maturities must be positive.")
    x = maturities / tau
    loading_1 = -np.expm1(-x) / x
    loading_2 = loading_1 - np.exp(-x)
    return np.column_stack([np.ones_like(x), loading_1, loading_2])


def fit_global_tau(
    observations: np.ndarray, maturities: np.ndarray, curve_name: str
) -> Tuple[float, np.ndarray, np.ndarray, float]:
    """Choose one stable tau per curve family; refit beta coefficients daily."""
    observations = np.asarray(observations, dtype=float)
    maturities = np.asarray(maturities, dtype=float)
    if observations.ndim != 2 or observations.shape[1] != len(maturities):
        raise ValueError("{} has inconsistent knot data dimensions.".format(curve_name))
    if not np.isfinite(observations).all():
        raise ValueError("{} knot data contain non-finite values.".format(curve_name))

    best_tau = None
    best_betas = None
    best_fitted = None
    best_sse = np.inf
    taus = np.geomspace(TAU_MIN_YEARS, TAU_MAX_YEARS, TAU_GRID_SIZE)
    for tau in taus:
        matrix = design_matrix(maturities, float(tau))
        if np.linalg.matrix_rank(matrix) < 3:
            continue
        betas = np.linalg.lstsq(matrix, observations.T, rcond=None)[0].T
        fitted = betas @ matrix.T
        sse = float(np.square(observations - fitted).sum())
        if sse < best_sse:
            best_tau = float(tau)
            best_betas = betas
            best_fitted = fitted
            best_sse = sse

    if best_tau is None or best_betas is None or best_fitted is None:
        raise RuntimeError("Could not fit a valid Nelson-Siegel model for " + curve_name)
    return best_tau, best_betas, best_fitted, best_sse


def evaluate_curves(betas: np.ndarray, maturities: np.ndarray, tau: float) -> np.ndarray:
    return np.asarray(betas) @ design_matrix(np.asarray(maturities), tau).T


def fit_curve_family(
    observations: np.ndarray,
    knot_maturities: np.ndarray,
    output_maturities: np.ndarray,
    curve_name: str,
) -> Dict[str, object]:
    tau, betas, fitted_knots, sse = fit_global_tau(
        observations, knot_maturities, curve_name
    )
    fitted_curve = evaluate_curves(betas, output_maturities, tau)
    residual = observations - fitted_knots
    diagnostics = {
        "curve": curve_name,
        "tau_years": tau,
        "lambda_per_year": 1.0 / tau,
        "n_dates": observations.shape[0],
        "n_knots": observations.shape[1],
        "pooled_rmse_percentage_points": float(np.sqrt(sse / observations.size)),
        "median_daily_rmse_percentage_points": float(
            np.sqrt(np.square(residual).mean(axis=1)).mean()
        ),
    }
    return {
        "tau": tau,
        "betas": betas,
        "fitted_knots": fitted_knots,
        "curve": fitted_curve,
        "diagnostics": diagnostics,
    }


def build_curves() -> Tuple[pd.DataFrame, pd.DataFrame]:
    ust = load_knot_series("UST", UST_KNOTS)
    tips = load_knot_series("TIPS", TIPS_KNOTS)
    common = ust.join(tips, how="inner").sort_index()
    if common.empty:
        raise ValueError("Treasury and TIPS knot data have no common dates.")

    ust_maturities = np.asarray(UST_KNOTS, dtype=float)
    tips_maturities = np.asarray(TIPS_KNOTS, dtype=float)
    output_maturities = np.arange(
        GRID_MIN_YEARS,
        GRID_MAX_YEARS + GRID_STEP_YEARS / 2,
        GRID_STEP_YEARS,
    )

    ust_observations = common[
        ["ust{}y".format(maturity) for maturity in UST_KNOTS]
    ].to_numpy(dtype=float)
    tips_observations = common[
        ["tips{}y".format(maturity) for maturity in TIPS_KNOTS]
    ].to_numpy(dtype=float)

    ust_fit = fit_curve_family(
        ust_observations, ust_maturities, output_maturities, "UST"
    )
    tips_fit = fit_curve_family(
        tips_observations, tips_maturities, output_maturities, "TIPS"
    )

    # Fit a Nelson-Siegel shift to observed-maturity spreads from the two fitted curves.
    shift_at_tips_knots = (
        tips_fit["fitted_knots"]
        - evaluate_curves(ust_fit["betas"], tips_maturities, ust_fit["tau"])
    )
    shift_fit = fit_curve_family(
        shift_at_tips_knots,
        tips_maturities,
        output_maturities,
        "TIPS_minus_UST_shift",
    )
    shift = shift_fit["curve"]

    # Anchor the independently fitted spread so the two TIPS curve segments meet at 5Y.
    five_year_index = int(np.flatnonzero(np.isclose(output_maturities, 5.0))[0])
    shift_anchor = (
        tips_fit["curve"][:, five_year_index]
        - evaluate_curves(
            ust_fit["betas"], np.asarray([5.0]), ust_fit["tau"]
        )[:, 0]
        - shift[:, five_year_index]
    )
    shift = shift + shift_anchor[:, np.newaxis]

    ust_curve = ust_fit["curve"]
    tips_short_curve = ust_curve + shift
    is_short_segment = output_maturities <= 5.0
    completed_tips_curve = tips_fit["curve"].copy()
    completed_tips_curve[:, is_short_segment] = tips_short_curve[:, is_short_segment]

    if not np.allclose(
        completed_tips_curve[:, five_year_index],
        tips_fit["curve"][:, five_year_index],
        atol=1e-10,
        rtol=0,
    ):
        raise RuntimeError("Completed TIPS curve is discontinuous at the 5Y join.")

    records = []
    for row_index, date in enumerate(common.index):
        for maturity_index, maturity in enumerate(output_maturities):
            records.append(
                {
                    "date": date.date().isoformat(),
                    "maturity_years": float(maturity),
                    "ust_ns_yield_pct": float(ust_curve[row_index, maturity_index]),
                    "tips_incomplete_ns_yield_pct": float(
                        tips_fit["curve"][row_index, maturity_index]
                    ),
                    "tips_minus_ust_shift_pct": float(shift[row_index, maturity_index]),
                    "tips_completed_yield_pct": float(
                        completed_tips_curve[row_index, maturity_index]
                    ),
                    "tips_segment": (
                        "UST_plus_NS_shift"
                        if maturity <= 5.0
                        else "TIPS_incomplete_curve_NS"
                    ),
                }
            )

    diagnostics = [
        ust_fit["diagnostics"],
        tips_fit["diagnostics"],
        shift_fit["diagnostics"],
    ]
    for item in diagnostics:
        item["date_start"] = common.index.min().date().isoformat()
        item["date_end"] = common.index.max().date().isoformat()
        item["output_maturity_min_years"] = GRID_MIN_YEARS
        item["output_maturity_max_years"] = GRID_MAX_YEARS
        item["output_maturity_step_years"] = GRID_STEP_YEARS
    diagnostics.append(
        {
            "curve": "TIPS_completed",
            "tau_years": np.nan,
            "lambda_per_year": np.nan,
            "n_dates": len(common),
            "n_knots": len(TIPS_KNOTS),
            "pooled_rmse_percentage_points": np.nan,
            "median_daily_rmse_percentage_points": np.nan,
            "date_start": common.index.min().date().isoformat(),
            "date_end": common.index.max().date().isoformat(),
            "output_maturity_min_years": GRID_MIN_YEARS,
            "output_maturity_max_years": GRID_MAX_YEARS,
            "output_maturity_step_years": GRID_STEP_YEARS,
            "join_maturity_years": 5.0,
            "join_max_abs_error_percentage_points": float(
                np.max(
                    np.abs(
                        completed_tips_curve[:, five_year_index]
                        - tips_fit["curve"][:, five_year_index]
                    )
                )
            ),
        }
    )
    return pd.DataFrame.from_records(records), pd.DataFrame(diagnostics)


def main() -> None:
    curves, diagnostics = build_curves()
    curves.to_csv(CURVE_OUTPUT, index=False, float_format="%.8f")
    diagnostics.to_csv(DIAGNOSTICS_OUTPUT, index=False, float_format="%.8f")
    print("Curve observations: {}".format(curves["date"].nunique()))
    print("Maturity grid: {:.2f}Y to {:.2f}Y in {:.2f}Y steps".format(
        GRID_MIN_YEARS, GRID_MAX_YEARS, GRID_STEP_YEARS
    ))
    print("Curve rows: {}".format(len(curves)))
    print("Curves: {}".format(CURVE_OUTPUT))
    print("Diagnostics: {}".format(DIAGNOSTICS_OUTPUT))
    print(diagnostics.to_string(index=False))


if __name__ == "__main__":
    main()
