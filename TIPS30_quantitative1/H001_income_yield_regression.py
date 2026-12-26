from pathlib import Path
import math

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy.stats import norm
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score


DATA_DIR = Path(__file__).resolve().parent
TOTAL_RETURN_FILE = "_BBGTIPS.csv"
PRICE_RETURN_FILE = "_TIPS5Ydf.csv"
REAL_YIELD_FILE = "TIPS5Y.csv"


def load_monthly_series(path, date_column, value_column, *, daily=False):
    frame = pd.read_csv(path, parse_dates=[date_column])
    if date_column not in frame or value_column not in frame:
        raise ValueError(f"{path.name} must contain {date_column!r} and {value_column!r}")

    frame = frame[[date_column, value_column]].copy()
    frame[value_column] = pd.to_numeric(frame[value_column], errors="coerce")
    frame = frame.dropna(subset=[date_column]).sort_values(date_column)
    frame["month"] = frame[date_column].dt.to_period("M")
    if not daily and frame["month"].duplicated().any():
        raise ValueError(f"{path.name} contains multiple return observations in a month")

    # Keep the last available market observation within each calendar month.
    monthly = frame.groupby("month", sort=True)[value_column].last()
    monthly.name = value_column
    return monthly


def build_regression_data():
    total_return = load_monthly_series(
        DATA_DIR / TOTAL_RETURN_FILE, "date", "BBGTIPS"
    )
    price_return = load_monthly_series(
        DATA_DIR / PRICE_RETURN_FILE, "date", "TIPS5Y"
    )
    real_yield = load_monthly_series(
        DATA_DIR / REAL_YIELD_FILE, "period", "value", daily=True
    )

    data = pd.concat(
        [
            total_return.rename("total_return"),
            price_return.rename("price_return"),
            real_yield.rename("real_yield_pct"),
        ],
        axis=1,
        join="inner",
    ).sort_index()
    data = data.replace([np.inf, -np.inf], np.nan).dropna()
    if (1 + data["price_return"] == 0).any():
        raise ValueError("Cannot decompose total return when price return equals -100%.")

    # Multiplicative return decomposition isolates the income return.
    data["income_return"] = (
        (1 + data["total_return"]) / (1 + data["price_return"]) - 1
    )
    data["prior_matched_month_yield_pct"] = data["real_yield_pct"].shift(1)
    data["yield_change_since_prior_match_pct"] = data["real_yield_pct"].diff()
    return data


def fit_univariate(data, rhs_column, rhs_label):
    sample = data[["income_return", rhs_column]].replace(
        [np.inf, -np.inf], np.nan
    ).dropna()
    if len(sample) < 3:
        raise ValueError(f"Not enough paired observations to fit {rhs_label}")

    x = sample[[rhs_column]]
    y = sample["income_return"]
    model = LinearRegression().fit(x, y)

    hac_lags = max(1, int(math.floor(4 * (len(sample) / 100) ** (2 / 9))))
    inference = sm.OLS(y, sm.add_constant(x, has_constant="add")).fit(
        cov_type="HAC",
        cov_kwds={"maxlags": hac_lags},
        use_t=False,
    )
    z_statistic = float(inference.tvalues[rhs_column])
    return {
        "rhs_variable": rhs_label,
        "n": len(sample),
        "slope": float(model.coef_[0]),
        "p_value": float(2 * norm.sf(abs(z_statistic))),
        "r_squared": float(r2_score(y, model.predict(x))),
        "hac_lags": hac_lags,
        "sample_start": str(sample.index[0]),
        "sample_end": str(sample.index[-1]),
    }


def markdown_table(rows, r_squared_label="R2"):
    headers = ["RHS variable", "N", "Slope", "p-value", r_squared_label]
    lines = [
        "| " + " | ".join(headers) + " |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    for row in rows:
        lines.append(
            f"| {row['rhs_variable']} | {row['n']} | {row['slope']:.5f} "
            f"| {row['p_value']:.3f} | {row['r_squared']:.3f} |"
        )
    return "\n".join(lines)


def run_analysis():
    data = build_regression_data()
    specifications = [
        ("real_yield_pct", "Month-end real yield"),
        ("prior_matched_month_yield_pct", "Prior month-end real yield"),
        (
            "yield_change_since_prior_match_pct",
            "Monthly change in real yield",
        ),
    ]
    results = [
        fit_univariate(data, column, label)
        for column, label in specifications
    ]

    results_path = DATA_DIR / "H001_regression_results.csv"
    pd.DataFrame(results).to_csv(results_path, index=False)
    sample_path = DATA_DIR / "H001_regression_sample.csv"
    data.rename_axis("month").to_csv(sample_path)

    missing_price_months = (
        load_monthly_series(DATA_DIR / TOTAL_RETURN_FILE, "date", "BBGTIPS")
        .index.difference(
            load_monthly_series(DATA_DIR / PRICE_RETURN_FILE, "date", "TIPS5Y").index
        )
    )
    report = [
        "# H001 — TIPS income-return and real-yield regression",
        "",
        "The dependent variable is the TIPS income return implied by the total- and "
        "price-return series: `(1 + total return) / (1 + price return) - 1`. "
        "This uses the multiplicative total-return decomposition.",
        "",
        "Daily 5-year TIPS real yields are converted to monthly observations using "
        "the last available market observation in each month. Regressions are "
        "simple OLS fits from sklearn `LinearRegression`; slope p-values use "
        "Newey-West/HAC standard errors with the automatic bandwidth rule. R² is "
        "the in-sample sklearn R².",
        "",
        "The prior-yield and yield-change rows use the previous available matched "
        "month in the return sample. Because the supplied price-return file omits "
        "some months, those lags can span more than one calendar month.",
        "",
        markdown_table(results, r_squared_label="R²"),
        "",
        f"Observations with total return but no supplied price return: "
        f"{len(missing_price_months)} months.",
        "",
        "These regressions describe associations and do not establish that real "
        "yields cause TIPS income returns to change.",
        "",
        "Full-precision results: `H001_regression_results.csv`. "
        "Aligned observations: `H001_regression_sample.csv`.",
        "",
    ]
    report_path = DATA_DIR / "H001_regression_results.md"
    report_path.write_text("\n".join(report), encoding="utf-8")
    return results, report_path, results_path, sample_path


if __name__ == "__main__":
    results, report_path, results_path, sample_path = run_analysis()
    print(markdown_table(results))
    print(f"\nReport: {report_path}")
    print(f"Results CSV: {results_path}")
    print(f"Regression sample: {sample_path}")
