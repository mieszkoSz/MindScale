import math

import numpy as np
import pandas as pd
import statsmodels.api as sm
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score

from cpi_quantitative_common import DATA_DIR, load_monthly_data


def hac_lags(count):
    return max(1, int(math.floor(4 * (count / 100) ** (2 / 9))))


def fit_lag(dependent, lag):
    data = load_monthly_data()
    data[f"DFF_lag_{lag}"] = data["DFF"].shift(lag)
    sample = data[[dependent, f"DFF_lag_{lag}"]].replace([np.inf, -np.inf], np.nan).dropna()
    x = sample[[f"DFF_lag_{lag}"]]
    y = sample[dependent]
    model = LinearRegression().fit(x, y)
    inference = sm.OLS(y, sm.add_constant(x, has_constant="add")).fit(
        cov_type="HAC",
        cov_kwds={"maxlags": hac_lags(len(sample))},
        use_t=False,
    )
    ci = inference.conf_int().loc[f"DFF_lag_{lag}"]
    return {
        "dependent": dependent,
        "lag_months": lag,
        "n": len(sample),
        "intercept": model.intercept_,
        "beta": model.coef_[0],
        "p_value": inference.pvalues[f"DFF_lag_{lag}"],
        "ci_lower": ci.iloc[0],
        "ci_upper": ci.iloc[1],
        "r_squared": r2_score(y, model.predict(x)),
    }


def run():
    lag_months = [0, 1, 3, 6, 9, 12]
    rows = []
    for lag in lag_months:
        rows.append(fit_lag("core_cpi_mom_pct", lag))
        rows.append(fit_lag("sp500_return_pct", lag))
    results = pd.DataFrame(rows)
    results_path = DATA_DIR / "federal_funds_lag_results.csv"
    results.to_csv(results_path, index=False)

    inflation = results[results["dependent"] == "core_cpi_mom_pct"]
    demand = results[results["dependent"] == "sp500_return_pct"]
    inflation_hits = inflation[inflation["p_value"] < 0.05]
    demand_hits = demand[demand["p_value"] < 0.05]

    inflation_result = (
        f"lagged CPI MoM relationships are statistically significant at "
        f"{', '.join(str(x) for x in inflation_hits['lag_months'].tolist())} "
        f"month(s)"
        if len(inflation_hits)
        else "lagged CPI MoM relationships are not statistically significant"
    )
    demand_result = (
        "a lagged market-demand proxy relationship is statistically significant"
        if len(demand_hits)
        else "the market-demand proxy has no statistically significant lagged relationship"
    )

    report = [
        "# Effective federal funds rate and lagged CPI/demand",
        "",
        "This model uses separate linear regressions of core CPI month-on-month inflation "
        "and monthly S&P 500 returns on DFF at lags of 0, 1, 3, 6, 9 and 12 months.",
        "",
        f"For inflation, {inflation_result}.",
        "",
        f"For demand, {demand_result}; S&P 500 returns are used only as a broad market-demand proxy because no direct demand series is present.",
        "",
        "These positive or negative DFF coefficients describe lagged association and do "
        "not prove that policy caused inflation or demand to move.",
        "",
        "| Dependent | DFF lag (months) | N | Beta | p-value | R-squared |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for _, row in results.iterrows():
        report.append(
            f"| {row['dependent']} | {row['lag_months']} | {row['n']} "
            f"| {row['beta']:.4f} | {row['p_value']:.4f} "
            f"| {row['r_squared']:.4f} |"
        )
    report_path = DATA_DIR / "federal_funds_lag_model.md"
    report_path.write_text("\n".join(report), encoding="utf-8")
    return results, report_path, results_path


if __name__ == "__main__":
    results, report_path, results_path = run()
    print(results.to_string(index=False))
    print(report_path)
