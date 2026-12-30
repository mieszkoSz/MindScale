"""Test monthly gold and dollar returns against real-yield repricing."""

from pathlib import Path
from typing import Dict, Tuple

import numpy as np
import pandas as pd
import statsmodels.api as sm


ROOT = Path(__file__).resolve().parent
TASKS = ROOT.parent
HAC_LAGS = 3


def monthly_yield(filename: str, prefix: str) -> pd.Series:
    frame = pd.read_csv(TASKS / "TASK001" / filename)
    frame["date"] = pd.to_datetime(frame["period"], errors="coerce")
    frame["value"] = pd.to_numeric(frame["value"], errors="coerce")
    frame = frame.dropna(subset=["date", "value"]).sort_values("date")
    frame["month"] = frame["date"].dt.to_period("M")
    return (
        frame.groupby("month", sort=True)
        .tail(1)
        .set_index("month")["value"]
        .rename(prefix)
    )


def monthly_price(filename: str, price_column: str, prefix: str) -> pd.Series:
    frame = pd.read_csv(TASKS / filename)
    frame["date"] = pd.to_datetime(frame["Date"], format="%m/%d/%Y", errors="coerce")
    frame["price"] = pd.to_numeric(
        frame[price_column].astype(str).str.replace(",", "", regex=False),
        errors="coerce",
    )
    frame = frame.dropna(subset=["date", "price"]).sort_values("date")
    frame["month"] = frame["date"].dt.to_period("M")
    result = frame.groupby("month", sort=True).tail(1).set_index("month")["price"]
    return result.rename(prefix)


def build_data() -> pd.DataFrame:
    series = [
        monthly_price("XAU_USD Historical Data.csv", "Price", "gold_price_usd"),
        monthly_price(
            "US Dollar Index Futures Historical Data.csv", "Price", "dxy_price"
        ),
        monthly_yield("TIPS10Y.csv", "tips10y"),
        monthly_yield("UST10Y.csv", "ust10y"),
        monthly_yield("TIPS30Y.csv", "tips30y"),
        monthly_yield("UST30Y.csv", "ust30y"),
    ]
    data = pd.concat(series, axis=1, join="inner").sort_index().dropna()
    data["gold_return_pct"] = np.log(data["gold_price_usd"]).diff() * 100
    data["dxy_return_pct"] = np.log(data["dxy_price"]).diff() * 100
    data["real10_change_pp"] = data["tips10y"].diff()
    data["breakeven10_proxy_change_pp"] = (data["ust10y"] - data["tips10y"]).diff()
    data["real30_change_pp"] = data["tips30y"].diff()
    data["breakeven30_proxy_change_pp"] = (data["ust30y"] - data["tips30y"]).diff()
    for column in [
        "real10_change_pp",
        "breakeven10_proxy_change_pp",
        "real30_change_pp",
        "breakeven30_proxy_change_pp",
    ]:
        data["lag1_" + column] = data[column].shift(1)
    return data


def fit_model(data: pd.DataFrame, target: str):
    features = [
        "real10_change_pp",
        "breakeven10_proxy_change_pp",
        "lag1_real10_change_pp",
        "lag1_breakeven10_proxy_change_pp",
    ]
    sample = data.dropna(subset=[target] + features).copy()
    if len(sample) < 20:
        raise ValueError("Fewer than 20 monthly observations for " + target)
    model = sm.OLS(
        sample[target], sm.add_constant(sample[features], has_constant="add")
    ).fit(
        cov_type="HAC",
        cov_kwds={"maxlags": min(HAC_LAGS, len(sample) - 1)},
        use_t=True,
    )
    return sample, model, features


def model_table(target: str, model, features) -> pd.DataFrame:
    rows = []
    for feature in features:
        low, high = model.conf_int().loc[feature]
        rows.append(
            {
                "target": target,
                "predictor": feature,
                "coefficient": float(model.params[feature]),
                "ci_low": float(low),
                "ci_high": float(high),
                "p_value": float(model.pvalues[feature]),
                "n": int(model.nobs),
                "r_squared": float(model.rsquared),
            }
        )
    return pd.DataFrame(rows)


def p_text(value: float) -> str:
    return "<0.001" if value < 0.001 else "{:.3f}".format(value)


def p_phrase(value: float) -> str:
    return "p < 0.001" if value < 0.001 else "p = {:.3f}".format(value)


def regime_summary(data: pd.DataFrame, target: str) -> pd.DataFrame:
    sample = data.dropna(subset=[target, "real10_change_pp"]).copy()
    sample["real_yield_regime"] = np.where(
        sample["real10_change_pp"] > 0,
        "10Y real yield rose",
        np.where(
            sample["real10_change_pp"] < 0,
            "10Y real yield fell",
            "10Y real yield unchanged",
        ),
    )
    return (
        sample.groupby("real_yield_regime")
        .agg(
            months=(target, "size"),
            mean_return_pct=(target, "mean"),
            median_return_pct=(target, "median"),
        )
        .reset_index()
    )


def main() -> None:
    data = build_data()
    gold_sample, gold_model, features = fit_model(data, "gold_return_pct")
    dxy_sample, dxy_model, _ = fit_model(data, "dxy_return_pct")
    results = pd.concat(
        [
            model_table("gold_return_pct", gold_model, features),
            model_table("dxy_return_pct", dxy_model, features),
        ],
        ignore_index=True,
    )
    gold_regime = regime_summary(gold_sample, "gold_return_pct")
    dxy_regime = regime_summary(dxy_sample, "dxy_return_pct")
    output = data.reset_index().rename(columns={"index": "month"})
    output["month"] = output["month"].astype(str)
    output.to_csv(ROOT / "gold_usd_yield_monthly.csv", index=False)
    results.to_csv(ROOT / "gold_usd_yield_regressions.csv", index=False)

    lines = [
        "# TASK010 — Real yields, gold, and the U.S. dollar",
        "",
        "## Data and design",
        "",
        "Monthly gold/USD and U.S. Dollar Index futures prices are aligned "
        "with month-end 10Y and 30Y TIPS and Treasury yields. Returns are "
        "100 × monthly log price changes. `UST − TIPS` is used as a "
        "breakeven-inflation **proxy**, not a pure expected-inflation series "
        "(it also contains inflation-risk and liquidity premia).",
        "",
        "For each asset, estimate a multivariate monthly return regression "
        "on contemporaneous and one-month-lagged changes in 10Y real yields "
        "and the 10Y breakeven proxy. HAC standard errors use three monthly "
        "lags. Return averages are also shown conditional on whether the "
        "10Y real yield rose or fell. This is observational, not causal.",
        "",
        "Aligned price/yield returns run from {} through {}; each regression "
        "uses {} observations.".format(
            str(data.index.min()), str(data.index.max()), int(gold_model.nobs)
        ),
        "",
        "## Regression results",
        "",
        "| Asset return | Predictor | β | HAC 95% CI | p-value | R² | N |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    for row in results.itertuples(index=False):
        lines.append(
            "| {} | {} | {:.3f} | [{:.3f}, {:.3f}] | {} | {:.3f} | {} |"
            .format(
                row.target,
                row.predictor,
                row.coefficient,
                row.ci_low,
                row.ci_high,
                p_text(row.p_value),
                row.r_squared,
                row.n,
            )
        )
    lines.extend(["", "## Return by real-yield direction", ""])
    for name, summary in [("Gold", gold_regime), ("Dollar index", dxy_regime)]:
        lines.extend(
            [
                "### {}".format(name),
                "",
                "| Real-yield regime | Months | Mean monthly return (%) | Median (%) |",
                "|---|---:|---:|---:|",
            ]
        )
        for row in summary.itertuples(index=False):
            lines.append(
                "| {} | {} | {:.3f} | {:.3f} |".format(
                    row.real_yield_regime,
                    row.months,
                    row.mean_return_pct,
                    row.median_return_pct,
                )
            )
        lines.append("")

    gold_real = results[
        (results.target == "gold_return_pct")
        & (results.predictor == "real10_change_pp")
    ].iloc[0]
    dxy_real = results[
        (results.target == "dxy_return_pct")
        & (results.predictor == "real10_change_pp")
    ].iloc[0]
    lines.extend(
        [
            "## Answer",
            "",
            "The contemporaneous 10Y real-yield coefficients are "
            "{:.3f} ({}) for gold and {:.3f} ({}) for the "
            "dollar index. On this sample, the data {} show a statistically "
            "reliable conditional relationship after including breakeven "
            "changes and one-month lags.".format(
                gold_real.coefficient,
                p_phrase(gold_real.p_value),
                dxy_real.coefficient,
                p_phrase(dxy_real.p_value),
                "do not" if gold_real.p_value >= 0.05 and dxy_real.p_value >= 0.05 else "do",
            ),
            "",
            "These are monthly associations from 72-or-fewer price "
            "observations, not structural FX or gold models. The DXY is an "
            "index futures price, not a bilateral exchange rate. The analysis "
            "does not observe foreign real rates, swap curves, carry, "
            "central-bank demand, or geopolitical risk. A USD real-rate "
            "coefficient alone therefore cannot identify the full "
            "interest-rate-parity channel.",
            "",
            "## Reproduction",
            "",
            "Run `python gold_usd_real_yield.py`. Outputs: "
            "`gold_usd_yield_monthly.csv` and "
            "`gold_usd_yield_regressions.csv`.",
            "",
        ]
    )
    (ROOT / "gold_usd_real_yield.md").write_text("\n".join(lines), encoding="utf-8")
    print("Gold model n={}, R2={:.3f}; DXY model n={}, R2={:.3f}".format(
        int(gold_model.nobs), gold_model.rsquared, int(dxy_model.nobs), dxy_model.rsquared
    ))
    print(results.to_string(index=False))


if __name__ == "__main__":
    main()
