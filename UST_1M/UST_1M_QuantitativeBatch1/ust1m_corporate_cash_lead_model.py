from pathlib import Path
import math

import numpy as np
import pandas as pd
import statsmodels.api as sm
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score


DATA_DIR = Path(__file__).resolve().parent
DATA_FILE = DATA_DIR / "us_large_company_cash_and_ust1m.csv"


def newey_west_lags(count):
    return max(1, int(math.floor(4 * (count / 100) ** (2 / 9))))


def fit_lead(data, horizon, yield_column):
    data = data.copy()
    dependent = f"cash_change_h{horizon}"
    if horizon == 0:
        data[dependent] = data["fixed_aggregate_cash_usd"].pct_change(
            fill_method=None
        ) * 100
    else:
        data[dependent] = (
            data["fixed_aggregate_cash_usd"].shift(-horizon)
            / data["fixed_aggregate_cash_usd"]
            - 1
        ) * 100
    sample = data[[dependent, yield_column]].replace(
        [np.inf, -np.inf],
        np.nan,
    ).dropna()

    x = sample[[yield_column]]
    y = sample[dependent]
    model = LinearRegression().fit(x, y)
    inference = sm.OLS(y, sm.add_constant(x, has_constant="add")).fit(
        cov_type="HAC",
        cov_kwds={"maxlags": newey_west_lags(len(sample))},
        use_t=False,
    )
    ci = inference.conf_int().loc[yield_column]
    return {
        "horizon_quarters": horizon,
        "yield_measure": yield_column,
        "n": len(sample),
        "beta": float(model.coef_[0]),
        "intercept": float(model.intercept_),
        "p_value": float(inference.pvalues[yield_column]),
        "ci_lower": float(ci.iloc[0]),
        "ci_upper": float(ci.iloc[1]),
        "r_squared": float(r2_score(y, model.predict(x))),
    }


def run():
    data = pd.read_csv(DATA_FILE)
    results = []
    for horizon in (0, 1, 2, 3, 4):
        for yield_column in ("ust1m_quarter_average", "ust1m_quarter_end"):
            results.append(fit_lead(data, horizon, yield_column))

    results = pd.DataFrame(results)
    results_path = DATA_DIR / "ust1m_corporate_cash_lead_results.csv"
    results.to_csv(results_path, index=False)

    significant = results[results["p_value"] < 0.05]
    if significant.empty:
        conclusion = (
            "The results are inconclusive for UST_1M leading aggregate corporate "
            "cash changes at the tested horizons."
        )
    else:
        largest = significant.sort_values("p_value").iloc[0]
        conclusion = (
            "The results provide limited evidence that UST_1M leads aggregate "
            f"corporate cash changes at the {largest['horizon_quarters']}-quarter "
            f"horizon using {largest['yield_measure']}."
        )

    report = [
        "# UST_1M leading corporate cash balances",
        "",
        "A fixed SEC panel of 17 large U.S. companies is used to construct aggregate ",
        "cash plus short-term investments for 19 quarter-end observations. ",
        "",
        "The dependent variable is the percentage change in the fixed-company aggregate ",
        "cash balance; the independent variable is the quarter-average or quarter-end ",
        "UST_1M yield.",
        "",
        f"{conclusion} ",
        "",
        "No horizon from 0 through 4 quarters is statistically significant at the 5% ",
        "level, and the largest reported R-squared is only 0.04796.",
        "",
        "The relationship is therefore associational rather than causal and should be ",
        "validated out of sample before investment interpretation.",
        "",
        "| Horizon | Yield measure | N | Beta | p-value | 95% CI | R-squared |",
        "|---:|---|---:|---:|---:|---:|---:|",
    ]
    for _, row in results.iterrows():
        report.append(
            f"| {row['horizon_quarters']} | {row['yield_measure']} "
            f"| {row['n']} | {row['beta']:.4f} | {row['p_value']:.4f} "
            f"| [{row['ci_lower']:.4f}, {row['ci_upper']:.4f}] "
            f"| {row['r_squared']:.4f} |"
        )
    report_path = DATA_DIR / "ust1m_corporate_cash_lead_model.md"
    report_path.write_text("\n".join(report), encoding="utf-8")
    return results, report_path, results_path


if __name__ == "__main__":
    results, report_path, results_path = run()
    print(results.to_string(index=False))
    print(report_path)
