from pathlib import Path
import math

import numpy as np
import pandas as pd
import statsmodels.api as sm
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score

from cpi_quantitative_common import DATA_DIR, load_monthly_data


def hac_lags(count):
    return max(1, int(math.floor(4 * (count / 100) ** (2 / 9))))


def fit(dependent, independent):
    data = load_monthly_data()
    sample = data[[dependent, independent]].replace([np.inf, -np.inf], np.nan).dropna()
    x = sample[[independent]]
    y = sample[dependent]
    model = LinearRegression().fit(x, y)
    inference = sm.OLS(y, sm.add_constant(x, has_constant="add")).fit(
        cov_type="HAC",
        cov_kwds={"maxlags": hac_lags(len(sample))},
        use_t=False,
    )
    ci = inference.conf_int().loc[independent]
    return {
        "model": "S&P 500 return on core CPI MoM",
        "n": len(sample),
        "intercept": model.intercept_,
        "beta": model.coef_[0],
        "p_value": inference.pvalues[independent],
        "ci_lower": ci.iloc[0],
        "ci_upper": ci.iloc[1],
        "r_squared": r2_score(y, model.predict(x)),
    }, sample


def run():
    result, sample = fit("sp500_return_pct", "core_cpi_mom_pct")
    results = pd.DataFrame([result])
    results_path = DATA_DIR / "core_inflation_equities_results.csv"
    results.to_csv(results_path, index=False)
    sample_path = DATA_DIR / "core_inflation_equities_sample.csv"
    sample.to_csv(sample_path)

    conclusion = (
        "The result is inconclusive for a statistical relationship"
        if result["p_value"] >= 0.05
        else "The result provides statistical evidence of a relationship"
    )
    report = [
        "# Core CPI and equity-market relationship",
        "",
        "The model tests the contemporaneous effect of core CPI month-on-month inflation "
        "on monthly S&P 500 price returns.",
        "",
        f"{conclusion}: the estimated coefficient is {result['beta']:.4f} "
        f"(p={result['p_value']:.4f}), with R-squared {result['r_squared']:.4f}.",
        "",
        f"The Newey-West 95% confidence interval is "
        f"[{result['ci_lower']:.4f}, {result['ci_upper']:.4f}], based on "
        f"{result['n']} aligned observations.",
        "",
        "A negative or positive coefficient would describe association rather than "
        "causality, because earnings revisions, policy surprises and risk-premium changes are also present.",
        "",
        "| Model | N | Beta | p-value | 95% CI | R-squared |",
        "|---|---:|---:|---:|---:|---:|",
        f"| S&P 500 return on core CPI MoM | {result['n']} | {result['beta']:.4f} "
        f"| {result['p_value']:.4f} | [{result['ci_lower']:.4f}, {result['ci_upper']:.4f}] "
        f"| {result['r_squared']:.4f} |",
    ]
    report_path = DATA_DIR / "core_inflation_equities_model.md"
    report_path.write_text("\n".join(report), encoding="utf-8")
    return result, report_path, results_path, sample_path


if __name__ == "__main__":
    result, report_path, results_path, sample_path = run()
    print(result)
    print(report_path)
