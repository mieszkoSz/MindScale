"""Describe and regress proxies for the 2025-26 long-end real-yield rise."""

from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
import pandas as pd
import statsmodels.api as sm


ROOT = Path(__file__).resolve().parent
TASKS = ROOT.parent
RECENT_START = pd.Period("2025-01", freq="M")
HAC_LAGS = 3


def monthly_yield(filename: str, label: str) -> pd.Series:
    frame = pd.read_csv(TASKS / "TASK001" / filename)
    frame["date"] = pd.to_datetime(frame["period"], errors="coerce")
    frame["value"] = pd.to_numeric(frame["value"], errors="coerce")
    frame = frame.dropna(subset=["date", "value"]).sort_values("date")
    frame["month"] = frame["date"].dt.to_period("M")
    return (
        frame.groupby("month", sort=True)
        .tail(1)
        .set_index("month")["value"]
        .rename(label)
    )


def build_data() -> pd.DataFrame:
    series = [
        monthly_yield("TIPS5Y.csv", "tips5y"),
        monthly_yield("TIPS10Y.csv", "tips10y"),
        monthly_yield("TIPS30Y.csv", "tips30y"),
        monthly_yield("UST30Y.csv", "ust30y"),
    ]
    data = pd.concat(series, axis=1, join="inner").sort_index()
    data["real_slope_30_5"] = data["tips30y"] - data["tips5y"]
    data["breakeven30_proxy"] = data["ust30y"] - data["tips30y"]

    repo = pd.read_csv(TASKS / "TASK006" / "REPO.csv")
    repo["date"] = pd.to_datetime(repo["period"], errors="coerce")
    repo["value"] = pd.to_numeric(repo["value"], errors="coerce")
    repo = repo.dropna(subset=["date", "value"])
    repo["month"] = repo["date"].dt.to_period("M")
    repo = repo.groupby("month")["value"].mean().rename("rrp_monthly_mean_bn")
    data = data.join(repo, how="left")

    credit = pd.read_csv(TASKS / "TASK007" / "BAMLC0A0CM.csv")
    credit["date"] = pd.to_datetime(credit["observation_date"], errors="coerce")
    credit["month"] = credit["date"].dt.to_period("M")
    credit["credit_spread_pct"] = pd.to_numeric(
        credit["BAMLC0A0CM"], errors="coerce"
    )
    credit = credit.dropna(subset=["month"]).set_index("month")["credit_spread_pct"]
    data = data.join(credit, how="left")

    productivity = pd.read_csv(TASKS / "TASK004" / "OPHNFB.csv")
    productivity["date"] = pd.to_datetime(
        productivity["observation_date"], errors="coerce"
    )
    productivity["index"] = pd.to_numeric(productivity["OPHNFB"], errors="coerce")
    productivity = productivity.dropna(subset=["date", "index"]).sort_values("date")
    productivity["quarter"] = productivity["date"].dt.to_period("Q")
    productivity = productivity.groupby("quarter", sort=True).tail(1)
    growth = productivity.set_index("quarter")["index"]
    growth = (np.log(growth).diff() * 400).shift(1)
    quarter_keys = pd.PeriodIndex(data.index.map(lambda month: month.asfreq("Q")), freq="Q")
    data["lagged_productivity_growth_pct"] = growth.reindex(quarter_keys).to_numpy()

    for column in [
        "tips5y",
        "tips10y",
        "tips30y",
        "ust30y",
        "real_slope_30_5",
        "breakeven30_proxy",
        "rrp_monthly_mean_bn",
        "credit_spread_pct",
    ]:
        data["change_" + column] = data[column].diff()
    data["lagged_credit_spread_change"] = data["change_credit_spread_pct"].shift(1)
    data.index.name = "month"
    return data


def fit_hac(data: pd.DataFrame, predictors: List[str]):
    sample = data.dropna(subset=["change_tips30y"] + predictors).copy()
    if len(sample) <= len(predictors) + 4:
        raise ValueError("Insufficient observations for predictors: " + str(predictors))
    fit = sm.OLS(
        sample["change_tips30y"],
        sm.add_constant(sample[predictors], has_constant="add"),
    ).fit(
        cov_type="HAC",
        cov_kwds={"maxlags": min(HAC_LAGS, len(sample) - 1)},
        use_t=True,
    )
    return sample, fit


def p_text(value: float) -> str:
    return "<0.001" if value < 0.001 else "{:.3f}".format(value)


def main() -> None:
    data = build_data()
    base_predictors = [
        "change_tips5y",
        "lagged_productivity_growth_pct",
        "change_rrp_monthly_mean_bn",
    ]
    credit_predictors = base_predictors + [
        "change_credit_spread_pct",
        "lagged_credit_spread_change",
    ]
    base_sample, base_model = fit_hac(data, base_predictors)
    credit_sample, credit_model = fit_hac(data, credit_predictors)
    recent = data.loc[data.index >= RECENT_START]
    baseline_start = data.loc[data.index < RECENT_START]
    if baseline_start.empty or recent.empty:
        raise ValueError("No observations on one side of the 2025-01 split.")

    changes = {
        "tips5y": recent["tips5y"].iloc[-1] - baseline_start["tips5y"].iloc[-1],
        "tips10y": recent["tips10y"].iloc[-1] - baseline_start["tips10y"].iloc[-1],
        "tips30y": recent["tips30y"].iloc[-1] - baseline_start["tips30y"].iloc[-1],
        "ust30y": recent["ust30y"].iloc[-1] - baseline_start["ust30y"].iloc[-1],
        "breakeven30_proxy": recent["breakeven30_proxy"].iloc[-1]
        - baseline_start["breakeven30_proxy"].iloc[-1],
        "real_slope_30_5": recent["real_slope_30_5"].iloc[-1]
        - baseline_start["real_slope_30_5"].iloc[-1],
    }

    output = data.reset_index().copy()
    output["month"] = output["month"].astype(str)
    output.to_csv(ROOT / "recent_yield_attribution_monthly.csv", index=False)
    lines = [
        "# TASK012 — What explains the 2025–2026 increase in real yields?",
        "",
        "## Executive answer",
        "",
        "The available `TASKS` data establish the size and maturity pattern "
        "of the real-yield repricing, but they do **not** identify a "
        "structural decomposition into expected real rates and real term "
        "premium. No term-premium/expected-rate model estimates, Treasury "
        "net-duration issuance, auction surprises, TIPS market-depth or "
        "institutional holdings data are present. The regressions below "
        "are proxy associations, not a causal event attribution.",
        "",
        "## Observed yield changes",
        "",
        "The table compares the last common month before 2025 with the "
        "last available observation on or after 2025-01 ({}). Changes are "
        "percentage points.".format(recent.index.max()),
        "",
        "| Series | Change since {} |".format(baseline_start.index.max()),
        "|---|---:|",
    ]
    for name, value in changes.items():
        lines.append("| {} | {:.3f} pp |".format(name, value))

    lines.extend(
        [
            "",
            "The 30Y breakeven proxy is `30Y nominal Treasury − 30Y TIPS`; "
            "it is not a pure inflation-expectations measure. The "
            "`30Y−5Y` real slope describes curve shape, not an identified "
            "term premium.",
            "",
            "## Proxy regressions",
            "",
            "Monthly 30Y TIPS yield changes are regressed on the concurrent "
            "5Y TIPS yield change (a shorter-tenor repricing proxy), "
            "one-quarter-lagged annualized nonfarm-business productivity "
            "growth, and the change in monthly average Federal Reserve "
            "overnight reverse-repurchase facility take-up (`RRPONTSYD`, "
            "USD billions). A shorter 2024–2026 sensitivity model adds the "
            "available corporate credit-spread change and its one-month lag. "
            "HAC errors use three monthly lags.",
            "",
            "This set does not contain direct expected-real-rate, fiscal "
            "duration-supply, TIPS liquidity, or investor-demand measures. "
            "The RRP series is facility take-up in dollars—not a repo "
            "interest rate and not a direct TIPS liquidity measure.",
            "",
            "| Model | N | Predictor | β | HAC 95% CI | p |",
            "|---|---:|---|---:|---:|---:|",
        ]
    )
    for label, sample, model, predictors in [
        ("Base", base_sample, base_model, base_predictors),
        ("Credit sensitivity", credit_sample, credit_model, credit_predictors),
    ]:
        for predictor in predictors:
            low, high = model.conf_int().loc[predictor]
            lines.append(
                "| {} | {} | {} | {:.4f} | [{:.4f}, {:.4f}] | {} |".format(
                    label,
                    len(sample),
                    predictor,
                    model.params[predictor],
                    low,
                    high,
                    p_text(model.pvalues[predictor]),
                )
            )
    lines.extend(
        [
            "",
            "The base model has R² = {:.3f} ({} observations); the credit "
            "sensitivity has R² = {:.3f} ({} observations). Their small "
            "samples and proxy regressors should not be treated as a "
            "decomposition of the real yield.".format(
                base_model.rsquared,
                len(base_sample),
                credit_model.rsquared,
                len(credit_sample),
            ),
            "",
            "## Interpretation",
            "",
            "The maturity comparison can show whether the repricing was "
            "concentrated at the long end; the 30Y-minus-5Y slope change "
            "above is one descriptive measure. The one-quarter-lagged "
            "productivity growth term is included to test a structural "
            "growth proxy without look-ahead from the same quarter. These "
            "proxies cannot distinguish persistent productivity news from "
            "a real term-premium shock, and no available data identify "
            "fiscal supply or institutional TIPS demand.",
            "",
            "## Conclusion and next data",
            "",
            "The evidence supports a descriptive account of the 2025–2026 "
            "real-curve move only. It does not answer how much came from "
            "expected future real short rates versus real term premiums. "
            "A defensible decomposition requires a published affine "
            "term-structure expected-rate/term-premium series or enough "
            "zero-coupon/forward-rate inputs to estimate and compare "
            "identified models; event attribution additionally needs "
            "dated net-duration issuance, macro surprises, TIPS liquidity "
            "and investor-positioning data.",
            "",
            "## Reproduction",
            "",
            "Run `python recent_yield_attribution.py`. It writes "
            "`recent_yield_attribution_monthly.csv`.",
            "",
        ]
    )
    (ROOT / "recent_yield_attribution.md").write_text(
        "\n".join(lines), encoding="utf-8"
    )
    print("Base model n={}, R2={:.3f}; credit model n={}, R2={:.3f}".format(
        len(base_sample), base_model.rsquared, len(credit_sample), credit_model.rsquared
    ))
    print("Yield changes:", changes)
    print("Wrote recent_yield_attribution.md")


if __name__ == "__main__":
    main()
