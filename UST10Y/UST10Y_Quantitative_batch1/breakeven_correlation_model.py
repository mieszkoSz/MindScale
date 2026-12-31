from pathlib import Path
import math

import numpy as np
import pandas as pd
import statsmodels.api as sm
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score
from statsmodels.tsa.stattools import adfuller


DATA_DIR = Path(__file__).resolve().parent
NOMINAL_FILE = DATA_DIR / "UST10Y.csv"
TIPS_FILE = DATA_DIR / "TIPS10Y.csv"


def load_daily_series():
    nominal = pd.read_csv(NOMINAL_FILE, parse_dates=["period"])
    tips = pd.read_csv(TIPS_FILE, parse_dates=["period"])

    nominal = nominal[["period", "value"]].rename(columns={"value": "ust10y"})
    tips = tips[["period", "value"]].rename(columns={"value": "tips10y"})
    data = nominal.merge(tips, on="period", how="inner")
    data = data.sort_values("period").drop_duplicates("period")
    data = data.set_index("period")
    data = data.replace([np.inf, -np.inf], np.nan).dropna()

    data["t10yie_proxy"] = data["ust10y"] - data["tips10y"]
    data["ust10y_change"] = data["ust10y"].diff()
    data["t10yie_change"] = data["t10yie_proxy"].diff()
    return data


def newey_west_lags(count):
    return max(1, int(math.floor(4 * (count / 100) ** (2 / 9))))


def fit_model(data, dependent, independent, label, hac_lags):
    sample = data[[dependent, independent]].dropna()
    x = sample[[independent]]
    y = sample[dependent]

    sklearn_model = LinearRegression().fit(x, y)
    ols_model = sm.OLS(y, sm.add_constant(x, has_constant="add"))
    inference = ols_model.fit(
        cov_type="HAC",
        cov_kwds={"maxlags": hac_lags},
        use_t=False,
    )

    beta = float(sklearn_model.coef_[0])
    intercept = float(sklearn_model.intercept_)
    ci = inference.conf_int().loc[independent]
    pearson = float(sample[dependent].corr(sample[independent]))
    adf_dependent = adfuller(
        sample[dependent], autolag="AIC", regression="c", result_object=True
    )
    adf_independent = adfuller(
        sample[independent], autolag="AIC", regression="c", result_object=True
    )

    return {
        "model": label,
        "n": len(sample),
        "dependent": dependent,
        "independent": independent,
        "intercept": intercept,
        "beta": beta,
        "p_value": float(inference.pvalues[independent]),
        "ci_lower": float(ci.iloc[0]),
        "ci_upper": float(ci.iloc[1]),
        "r_squared": float(r2_score(y, sklearn_model.predict(x))),
        "pearson_correlation": pearson,
        "hac_lags": hac_lags,
        "adf_dependent_p": float(adf_dependent[1]),
        "adf_independent_p": float(adf_independent[1]),
    }


def markdown_table(results):
    headers = [
        "Model",
        "N",
        "Beta",
        "HAC p-value",
        "95% CI",
        "Pearson r",
        "R-squared",
    ]
    lines = [
        "| " + " | ".join(headers) + " |",
        "| --- | ---: | ---: | ---: | --- | ---: | ---: |",
    ]
    for row in results:
        lines.append(
            f"| {row['model']} | {row['n']} | {row['beta']:.5f} "
            f"| {row['p_value']:.3e} "
            f"| [{row['ci_lower']:.5f}, {row['ci_upper']:.5f}] "
            f"| {row['pearson_correlation']:.5f} "
            f"| {row['r_squared']:.5f} |"
        )
    return "\n".join(lines)


def run_analysis():
    daily = load_daily_series()

    monthly = (
        daily[["ust10y", "tips10y", "t10yie_proxy"]]
        .resample("ME")
        .last()
    )
    monthly["ust10y_change"] = monthly["ust10y"].diff()
    monthly["t10yie_change"] = monthly["t10yie_proxy"].diff()

    specifications = [
        (daily, "ust10y", "t10yie_proxy", "Daily levels"),
        (daily, "ust10y_change", "t10yie_change", "Daily changes"),
        (monthly, "ust10y", "t10yie_proxy", "Month-end levels"),
        (monthly, "ust10y_change", "t10yie_change", "Month-end changes"),
    ]
    results = []
    for frame, dependent, independent, label in specifications:
        sample = frame[[dependent, independent]].dropna()
        results.append(
            fit_model(
                sample,
                dependent,
                independent,
                label,
                newey_west_lags(len(sample)),
            )
        )

    data_path = DATA_DIR / "ust10y_tips10y_breakeven_daily.csv"
    daily.to_csv(data_path)
    monthly_path = DATA_DIR / "ust10y_tips10y_breakeven_monthly.csv"
    monthly.to_csv(monthly_path)
    results_path = DATA_DIR / "breakeven_correlation_results.csv"
    pd.DataFrame(results).to_csv(results_path, index=False)

    report = [
        "# UST10Y and 10-year breakeven inflation correlation",
        "",
        "## Data and variable",
        "",
        "The nominal 10-year Treasury yield is from `UST10Y.csv`. The 10-year TIPS ",
        "real yield is from `TIPS10Y.csv`. The T10YIE-style proxy is computed on ",
        "matched dates as:",
        "",
        "`T10YIE proxy = UST10Y - TIPS10Y`.",
        "",
        "This is an inflation-compensation proxy, not a guarantee that it equals the ",
        "published FRED T10YIE series. It is not exactly a pure inflation expectation ",
        "because TIPS liquidity and inflation-risk premia can affect the spread.",
        "",
        "## Regression results",
        "",
        "For each specification:",
        "",
        "`UST10Y = intercept + beta * T10YIE_proxy + error`.",
        "",
        "A positive beta and p < 0.05 in the daily-change specification indicate ",
        "same-direction short-run co-movement. P-values use Newey-West HAC standard ",
        "errors; sklearn `LinearRegression` supplies the point estimates and R-squared.",
        "",
        markdown_table(results),
        "",
        "## Interpretation",
        "",
        "The daily-change result is the recommended test for a contemporaneous ",
        "correlation. Level regressions can be affected by shared trend/nonstationarity ",
        "and are interpreted only as long-run descriptive associations. The ADF p-values ",
        "for levels and changes are included in the CSV to make the stationarity issue ",
        "explicit.",
        "",
        "This model establishes statistical correlation only. It does not prove that ",
        "breakeven inflation causes UST10Y, that UST10Y causes breakeven inflation, or ",
        "that either relationship is causal.",
        "",
        "## Files",
        "",
        "- `breakeven_correlation_results.csv`: full coefficients and diagnostics.",
        "- `ust10y_tips10y_breakeven_daily.csv`: matched daily observations.",
        "- `ust10y_tips10y_breakeven_monthly.csv`: month-end observations.",
        "",
    ]
    report_path = DATA_DIR / "breakeven_correlation_results.md"
    report_path.write_text("\n".join(report), encoding="utf-8")
    return results, report_path, results_path, data_path, monthly_path


if __name__ == "__main__":
    results, report_path, results_path, data_path, monthly_path = run_analysis()
    print(markdown_table(results))
    print(f"\nReport: {report_path}")
