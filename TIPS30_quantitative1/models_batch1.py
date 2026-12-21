from pathlib import Path
import warnings

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score
import statsmodels.api as sm
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.tsa.stattools import adfuller
from statsmodels.tools.sm_exceptions import ConvergenceWarning, EstimationWarning


DATA_DIR = Path(__file__).resolve().parent
MIN_REGIME_MONTHS = 18
MAX_REGIMES = 4


def read_monthly_values(path, date_column, value_column, *, daily=False):
    frame = pd.read_csv(path, parse_dates=[date_column])
    frame["month"] = frame[date_column].dt.to_period("M")
    if daily:
        frame = frame.sort_values(date_column).groupby("month", as_index=False).tail(1)
    if frame["month"].duplicated().any():
        raise ValueError(f"Multiple observations per month in {path.name}")
    return frame.set_index("month")[value_column].astype(float)


def load_aligned_data():
    master = pd.read_csv(DATA_DIR / "data_batch1.csv", parse_dates=["date"])
    master["month"] = master["date"].dt.to_period("M")
    if master["month"].duplicated().any():
        raise ValueError("data_batch1.csv contains duplicate months")
    master = master.set_index("month")

    tips = read_monthly_values(
        DATA_DIR / "TIPS30Y.csv", "period", "value", daily=True
    ).rename("TIPS30Y")
    cpi = read_monthly_values(DATA_DIR / "CPI.csv", "period", "value").rename("CPI")

    # Keep master timestamps; each long-format series is joined by calendar month.
    aligned = master.join(tips, how="left").join(cpi, how="left").sort_index()
    if aligned["TIPS30Y"].isna().any():
        missing = aligned.index[aligned["TIPS30Y"].isna()].astype(str).tolist()
        raise ValueError(f"Missing TIPS30Y observations for months: {missing}")
    aligned["TIPS30Y_return"] = aligned["TIPS30Y"].pct_change(fill_method=None)
    aligned["TIPPRICE_PROXY_return"] = aligned["TIPPRICE_PROXY"].pct_change(
        fill_method=None
    )
    prior_year_months = pd.PeriodIndex(aligned.index - 12, freq="M")
    prior_year_cpi = pd.Series(
        cpi.reindex(prior_year_months).to_numpy(), index=aligned.index
    )
    aligned["CPI_yoy_pct"] = (aligned["CPI"] / prior_year_cpi - 1) * 100
    aligned["IMPPR_real"] = aligned["IMPPR"] - aligned["CPI_yoy_pct"]
    aligned["IMPPR_real_return"] = aligned["IMPPR_real"].pct_change(
        fill_method=None
    )
    aligned["THREEFYTP10_return"] = aligned["THREEFYTP10"].pct_change(
        fill_method=None
    )
    return aligned


def fit_linear_model(data, dependent, independent, label):
    sample = data[[dependent, independent]].replace([np.inf, -np.inf], np.nan).dropna()
    if len(sample) < 2:
        raise ValueError(f"Not enough observations to fit {label}")
    x = sample[[independent]]
    y = sample[dependent]
    model = LinearRegression().fit(x, y)
    hac_lags = max(1, int(np.floor(4 * (len(sample) / 100) ** (2 / 9))))
    inference = sm.OLS(
        y, sm.add_constant(x, has_constant="add")
    ).fit(cov_type="HAC", cov_kwds={"maxlags": hac_lags})
    stationarity = []
    for variable, role in ((dependent, "Dependent"), (independent, "Independent")):
        test = adfuller(sample[variable].to_numpy(), autolag="AIC", result_object=True)
        stationarity.append(
            {
                "model": label,
                "role": role,
                "variable": variable,
                "adf_statistic": test.statistic,
                "p_value": test.pvalue,
                "lags": test.lags,
                "observations": test.nobs,
                "critical_value_5pct": test.critical_values["5%"],
                "stationary_at_5pct": test.pvalue < 0.05,
            }
        )
    return (
        {
            "model": label,
            "n": len(sample),
            "intercept": model.intercept_,
            "slope": model.coef_[0],
            "slope_p_value": inference.pvalues[independent],
            "r_squared": r2_score(y, model.predict(x)),
        },
        stationarity,
    )


def segment_sse(prefix_sum, prefix_square_sum, start, end):
    count = end - start
    total = prefix_sum[end] - prefix_sum[start]
    square_total = prefix_square_sum[end] - prefix_square_sum[start]
    return max(0.0, square_total - total * total / count)


def detect_mean_shift_regimes(values):
    # Dynamic-programming mean shifts; BIC penalizes extra regimes and breakpoints.
    y = np.asarray(values, dtype=float)
    n = len(y)
    max_regimes = min(MAX_REGIMES, n // MIN_REGIME_MONTHS)
    prefix_sum = np.concatenate(([0.0], np.cumsum(y)))
    prefix_square_sum = np.concatenate(([0.0], np.cumsum(y * y)))
    costs = np.full((max_regimes + 1, n + 1), np.inf)
    previous = np.full((max_regimes + 1, n + 1), -1, dtype=int)

    for end in range(MIN_REGIME_MONTHS, n + 1):
        costs[1, end] = segment_sse(prefix_sum, prefix_square_sum, 0, end)
    for regimes in range(2, max_regimes + 1):
        for end in range(regimes * MIN_REGIME_MONTHS, n + 1):
            starts = range(
                (regimes - 1) * MIN_REGIME_MONTHS, end - MIN_REGIME_MONTHS + 1
            )
            best_start = min(
                starts,
                key=lambda start: costs[regimes - 1, start]
                + segment_sse(prefix_sum, prefix_square_sum, start, end),
            )
            costs[regimes, end] = costs[regimes - 1, best_start] + segment_sse(
                prefix_sum, prefix_square_sum, best_start, end
            )
            previous[regimes, end] = best_start

    scores = {
        regimes: n * np.log(max(costs[regimes, n] / n, np.finfo(float).tiny))
        + (2 * regimes - 1) * np.log(n)
        for regimes in range(1, max_regimes + 1)
    }
    selected = min(scores, key=scores.get)
    boundaries = [n]
    end = n
    for regimes in range(selected, 1, -1):
        end = previous[regimes, end]
        boundaries.append(end)
    boundaries.append(0)
    boundaries.sort()
    return list(zip(boundaries[:-1], boundaries[1:]))


def fit_best_arima(values):
    best_result = None
    best_order = None
    for differencing in (0, 1):
        for autoregressive in range(3):
            for moving_average in range(3):
                order = (autoregressive, differencing, moving_average)
                trend = "c" if differencing == 0 else "n"
                try:
                    with warnings.catch_warnings():
                        warnings.simplefilter("ignore", ConvergenceWarning)
                        warnings.simplefilter("ignore", EstimationWarning)
                        result = ARIMA(values, order=order, trend=trend).fit()
                except (ValueError, np.linalg.LinAlgError, RuntimeError):
                    continue
                if not result.mle_retvals.get("converged", True):
                    continue
                if best_result is None or result.aic < best_result.aic:
                    best_result, best_order = result, order
    if best_result is None:
        raise RuntimeError("Could not fit a converged ARIMA candidate")
    return best_result, best_order


def arima_regime_results(series):
    regimes = detect_mean_shift_regimes(series.to_numpy())
    records = []
    for start, end in regimes:
        segment = series.iloc[start:end]
        result, order = fit_best_arima(segment)
        stationary_ar = bool(np.all(np.abs(result.arroots) > 1))
        adf_p = adfuller(
            segment.to_numpy(), autolag="AIC", result_object=True
        ).pvalue
        long_run_mean = np.nan
        mean_level_p = np.nan
        if order[1] == 0 and stationary_ar:
            ar_sum = float(np.sum(result.arparams)) if order[0] else 0.0
            denominator = 1.0 - ar_sum
            if abs(denominator) > 1e-8:
                parameters = pd.Series(result.params, index=result.param_names)
                parameter_p_values = pd.Series(
                    result.pvalues, index=result.param_names
                )
                long_run_mean = float(parameters["const"] / denominator)
                mean_level_p = float(parameter_p_values["const"])
        records.append(
            {
                "start": str(segment.index[0]),
                "end": str(segment.index[-1]),
                "months": len(segment),
                "ARIMA": str(order),
                "AIC": result.aic,
                "ADF_p": adf_p,
                "stationary_AR": stationary_ar,
                "estimated_long_run_mean": long_run_mean,
                "mean_level_p_value": mean_level_p,
                "significant_mean_reversion": bool(
                    order[1] == 0
                    and stationary_ar
                    and adf_p < 0.05
                    and mean_level_p < 0.05
                ),
            }
        )
    return records


def markdown_table(headers, rows):
    def cell(value):
        if pd.isna(value):
            return "NA"
        if isinstance(value, (float, np.floating)):
            return f"{value:.6g}"
        return str(value).replace("|", "\\|").replace("\n", " ")

    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
    ]
    lines.extend(
        "| " + " | ".join(cell(value) for value in row) + " |" for row in rows
    )
    return "\n".join(lines)


def write_markdown_report(fit_results, stationarity_results, arima_results, data):
    fit_columns = [
        "model",
        "n",
        "intercept",
        "slope",
        "slope_p_value",
        "r_squared",
    ]
    adf_columns = [
        "model",
        "role",
        "variable",
        "adf_statistic",
        "p_value",
        "lags",
        "observations",
        "critical_value_5pct",
        "stationary_at_5pct",
    ]
    arima_columns = [
        "start",
        "end",
        "months",
        "ARIMA",
        "AIC",
        "ADF_p",
        "estimated_long_run_mean",
        "mean_level_p_value",
        "significant_mean_reversion",
    ]
    missing_inflation = data.index[data["CPI_yoy_pct"].isna()].astype(str).tolist()
    missing_note = (
        ", ".join(missing_inflation) if missing_inflation else "None"
    )
    report = [
        "# Model and stationarity results",
        "",
        "Simple returns are month-over-month percentage changes. Model 3 uses the "
        "simple return of `IMPPR - CPI YoY` (rates and inflation in percentage "
        "points); Model 4 uses the simple return of `THREEFYTP10`.",
        "",
        "Linear models are fitted with sklearn `LinearRegression`. Slope p-values "
        "are two-sided OLS t-tests with Newey-West HAC standard errors (automatic "
        "bandwidth) from the same sample. ADF tests use "
        "AIC-selected lag lengths; their null is a unit root, so p < 0.05 is "
        "evidence of stationarity. Tests are run separately on each model's "
        "pairwise-complete dependent and independent series.",
        "",
        "## Linear regression fits",
        "",
        markdown_table(
            fit_columns,
            [
                [record[column] for column in fit_columns]
                for record in fit_results
            ],
        ),
        "",
        "## ADF stationarity tests",
        "",
        markdown_table(
            adf_columns,
            [
                [record[column] for column in adf_columns]
                for record in stationarity_results
            ],
        ),
        "",
        "## ARIMA by regime",
        "",
        "Regimes are detected by dynamic-programming piecewise-constant mean "
        "segmentation, with BIC selecting up to four regimes and a minimum of "
        "18 months each. Within each regime, the lowest-AIC converged ARIMA "
        "candidate among p,q = 0..2 and d = 0,1 is reported.",
        "",
        "A statistically significant natural mean-reverting level requires d=0, "
        "stationary AR roots, ADF p < 0.05, and a constant-term p < 0.05 "
        "(test of the implied long-run level against zero).",
        "",
        markdown_table(
            arima_columns,
            [
                [record[column] for column in arima_columns]
                for record in arima_results
            ],
        ),
        "",
        f"CPI YoY was unavailable for these master months (excluded from Model 3): "
        f"{missing_note}.",
        "",
    ]
    report_path = DATA_DIR / "model_results.md"
    report_path.write_text("\n".join(report), encoding="utf-8")
    return report_path


def main():
    data = load_aligned_data()

    # Model 1: TIPS yield return on proxy price return.
    # Model 2: Reverse the dependent and independent returns.
    # Model 3: TIPS yield return on inflation-adjusted policy-rate return.
    # Model 4: TIPS yield return on THREEFYTP10 return.
    model_specs = [
        fit_linear_model(
            data,
            "TIPS30Y_return",
            "TIPPRICE_PROXY_return",
            "TIPS30Y return ~ TIPPRICE_PROXY return",
        ),
        fit_linear_model(
            data,
            "TIPPRICE_PROXY_return",
            "TIPS30Y_return",
            "TIPPRICE_PROXY return ~ TIPS30Y return",
        ),
        fit_linear_model(
            data,
            "TIPS30Y_return",
            "IMPPR_real_return",
            "TIPS30Y return ~ real IMPPR return",
        ),
        fit_linear_model(
            data,
            "TIPS30Y_return",
            "THREEFYTP10_return",
            "TIPS30Y return ~ THREEFYTP10 return",
        ),
    ]
    linear_results = [result for result, _ in model_specs]
    stationarity_results = [
        test for _, tests in model_specs for test in tests
    ]
    arima_results = arima_regime_results(data["TIPS30Y"])
    report_path = write_markdown_report(
        linear_results, stationarity_results, arima_results, data
    )
    print(f"Analysis results saved to {report_path}")


if __name__ == "__main__":
    main()
