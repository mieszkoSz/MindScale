"""Test whether observed real-curve slopes predict next-quarter GDP growth."""

from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
import pandas as pd
import statsmodels.api as sm
from sklearn.metrics import mean_absolute_error, mean_squared_error


ROOT = Path(__file__).resolve().parent
TASKS = ROOT.parent
MIN_TRAIN = 12
HAC_LAGS = 1
TARGETS = {
    "nominal_gdp_growth_annualized_pct": "Nominal GDP growth",
    "productivity_growth_annualized_pct": "Productivity growth (secondary)",
}


def quarterly_yield(name: str) -> pd.Series:
    frame = pd.read_csv(TASKS / "TASK001" / name)
    frame["date"] = pd.to_datetime(frame["period"], errors="coerce")
    frame["value"] = pd.to_numeric(frame["value"], errors="coerce")
    frame = frame.dropna(subset=["date", "value"]).sort_values("date")
    frame["quarter"] = frame["date"].dt.to_period("Q")
    return (
        frame.groupby("quarter", sort=True)
        .tail(1)
        .set_index("quarter")["value"]
    )


def build_data() -> pd.DataFrame:
    yield_data = pd.concat(
        {
            "tips5": quarterly_yield("TIPS5Y.csv"),
            "tips10": quarterly_yield("TIPS10Y.csv"),
            "tips30": quarterly_yield("TIPS30Y.csv"),
            "ust5": quarterly_yield("UST5Y.csv"),
            "ust10": quarterly_yield("UST10Y.csv"),
            "ust30": quarterly_yield("UST30Y.csv"),
        },
        axis=1,
        join="inner",
    ).sort_index()

    productivity = pd.read_csv(TASKS / "TASK004" / "OPHNFB.csv")
    productivity["date"] = pd.to_datetime(
        productivity["observation_date"], errors="coerce"
    )
    productivity["index"] = pd.to_numeric(productivity["OPHNFB"], errors="coerce")
    productivity = productivity.dropna(subset=["date", "index"]).sort_values("date")
    productivity["quarter"] = productivity["date"].dt.to_period("Q")
    productivity = productivity.groupby("quarter", sort=True).tail(1)
    productivity = productivity.set_index("quarter")["index"].to_frame()
    productivity["productivity_growth_annualized_pct"] = (
        np.log(productivity["index"]).diff() * 400
    )

    gdp = pd.read_csv(TASKS / "USGDP.csv")
    gdp["date"] = pd.to_datetime(gdp["period"], errors="coerce")
    gdp["value"] = pd.to_numeric(gdp["value"], errors="coerce")
    gdp = gdp.dropna(subset=["date", "value"]).sort_values("date")
    gdp["quarter"] = gdp["date"].dt.to_period("Q")
    gdp = gdp.groupby("quarter", sort=True).tail(1)
    gdp = gdp.set_index("quarter")["value"].to_frame()
    gdp["nominal_gdp_growth_annualized_pct"] = np.log(gdp["value"]).diff() * 400

    data = yield_data.join(
        productivity[["productivity_growth_annualized_pct"]], how="inner"
    ).join(gdp[["nominal_gdp_growth_annualized_pct"]], how="inner")
    data["real_slope_30_5"] = data["tips30"] - data["tips5"]
    data["real_slope_30_10"] = data["tips30"] - data["tips10"]
    data["real_slope_10_5"] = data["tips10"] - data["tips5"]
    data["nominal_slope_30_5"] = data["ust30"] - data["ust5"]
    for target in TARGETS:
        data["next_quarter_" + target] = data[target].shift(-1)
    data.index.name = "quarter"
    return data


def evaluate_predictor(
    data: pd.DataFrame, predictor: str, target: str
) -> Tuple[Dict[str, object], pd.DataFrame]:
    target_column = "next_quarter_" + target
    sample = data.dropna(
        subset=[predictor, target_column]
    ).copy()
    if len(sample) <= MIN_TRAIN:
        raise ValueError(
            "Insufficient aligned quarters to evaluate {} for {}.".format(
                predictor, target
            )
        )

    design = sm.add_constant(sample[[predictor]], has_constant="add")
    model = sm.OLS(
        sample[target_column], design
    ).fit(
        cov_type="HAC",
        cov_kwds={"maxlags": min(HAC_LAGS, len(sample) - 1)},
        use_t=True,
    )

    records = []
    for i in range(MIN_TRAIN, len(sample)):
        train = sample.iloc[:i]
        test = sample.iloc[i : i + 1]
        slope_design = sm.add_constant(train[[predictor]], has_constant="add")
        slope_model = sm.OLS(
            train[target_column], slope_design
        ).fit()
        prediction = float(
            slope_model.predict(
                sm.add_constant(test[[predictor]], has_constant="add")
            ).iloc[0]
        )
        records.append(
            {
                "quarter": str(test.index[0]),
                "target": target,
                "predictor": predictor,
                "actual_growth_pct": float(test[target_column].iloc[0]),
                "slope_prediction_pct": prediction,
                "historical_mean_prediction_pct": float(train[target_column].mean()),
                "prior_growth_prediction_pct": float(train[target_column].iloc[-1]),
            }
        )
    forecasts = pd.DataFrame(records)
    actual = forecasts["actual_growth_pct"].to_numpy()
    slope_pred = forecasts["slope_prediction_pct"].to_numpy()
    mean_pred = forecasts["historical_mean_prediction_pct"].to_numpy()
    ar_pred = forecasts["prior_growth_prediction_pct"].to_numpy()
    baseline_sse = float(np.square(actual - mean_pred).sum())
    result = {
        "target": target,
        "target_label": TARGETS[target],
        "predictor": predictor,
        "n_in_sample": len(sample),
        "beta": float(model.params[predictor]),
        "beta_ci_low": float(model.conf_int().loc[predictor, 0]),
        "beta_ci_high": float(model.conf_int().loc[predictor, 1]),
        "p_value": float(model.pvalues[predictor]),
        "r_squared": float(model.rsquared),
        "oos_n": len(forecasts),
        "oos_rmse": float(mean_squared_error(actual, slope_pred) ** 0.5),
        "mean_baseline_rmse": float(mean_squared_error(actual, mean_pred) ** 0.5),
        "ar1_baseline_rmse": float(mean_squared_error(actual, ar_pred) ** 0.5),
        "oos_mae": float(mean_absolute_error(actual, slope_pred)),
        "oos_r2_vs_mean": (
            1.0 - float(np.square(actual - slope_pred).sum()) / baseline_sse
            if baseline_sse > 0
            else np.nan
        ),
    }
    return result, forecasts


def main() -> None:
    data = build_data()
    predictors = [
        "real_slope_30_5",
        "real_slope_30_10",
        "real_slope_10_5",
        "nominal_slope_30_5",
    ]
    results = []
    forecasts = []
    for target in TARGETS:
        for predictor in predictors:
            result, prediction = evaluate_predictor(data, predictor, target)
            results.append(result)
            forecasts.append(prediction)
    result_frame = pd.DataFrame(results)
    forecast_frame = pd.concat(forecasts, ignore_index=True)
    output = data.reset_index().copy()
    output["quarter"] = output["quarter"].astype(str)
    output.to_csv(ROOT / "real_curve_growth_quarterly.csv", index=False)
    result_frame.to_csv(ROOT / "predictive_growth_results.csv", index=False)
    forecast_frame.to_csv(ROOT / "predictive_growth_forecasts.csv", index=False)

    primary = result_frame[
        (result_frame["target"] == "nominal_gdp_growth_annualized_pct")
        & (result_frame["predictor"] == "real_slope_30_5")
    ].iloc[0]
    positive = primary["beta"] > 0
    significant = primary["p_value"] < 0.05
    forecast_better = primary["oos_rmse"] < primary["mean_baseline_rmse"]
    if positive and significant and primary["oos_r2_vs_mean"] > 0:
        conclusion = (
            "The 30Y-5Y real slope is positively associated with next-quarter "
            "nominal GDP growth and improves the expanding-window forecast "
            "against the historical-mean baseline in this short sample."
        )
    elif not forecast_better:
        conclusion = (
            "The 30Y-5Y slope does not beat the expanding historical-mean "
            "forecast for nominal GDP growth on RMSE. This short sample "
            "therefore provides no reliable out-of-sample evidence that "
            "the real slope predicts nominal GDP growth."
        )
    else:
        conclusion = (
            "The 30Y-5Y slope forecast beats the historical-mean RMSE for "
            "nominal GDP growth in this small test window, but its coefficient "
            "is not significantly positive; predictive evidence is weak."
        )

    lines = [
        "# TASK005 — Can the real yield-curve slope predict future growth?",
        "",
        "## Research question and data",
        "",
        "This task tests whether real TIPS curve slopes predict future "
        "economic growth, using the quarterly `USGDP.csv` series as the "
        "primary outcome. Its units identify it as **nominal GDP** in "
        "billions of dollars at a seasonally adjusted annual rate. The "
        "target is annualized quarter-over-quarter nominal GDP growth, "
        "`400 × Δlog(GDP)`. Nonfarm business productivity growth (`OPHNFB`) "
        "is retained as a secondary structural-growth proxy.",
        "",
        "Daily real and nominal yields are sampled at the last observation "
        "in each quarter. Predictors measured in quarter `t` forecast "
        "nominal GDP growth in quarter `t+1`. Slopes are `30Y-5Y`, "
        "`30Y-10Y`, and `10Y-5Y`; nominal Treasury `30Y-5Y` is a benchmark. "
        "Nominal GDP growth combines real output growth and price inflation, "
        "so this result is not a test of real-GDP growth alone. This is not "
        "real-time vintage validation; GDP revisions and publication-lag "
        "vintages are unavailable.",
        "",
        "Nominal-GDP models use {} aligned predictor/target quarters and "
        "{} expanding-window held-out quarters. The productivity robustness "
        "models use {} quarters and {} held-out quarters. Forecasts begin "
        "after {} training observations.".format(
            int(result_frame.loc[result_frame.target.eq("nominal_gdp_growth_annualized_pct"), "n_in_sample"].max()),
            int(result_frame.loc[result_frame.target.eq("nominal_gdp_growth_annualized_pct"), "oos_n"].min()),
            int(result_frame.loc[result_frame.target.eq("productivity_growth_annualized_pct"), "n_in_sample"].max()),
            int(result_frame.loc[result_frame.target.eq("productivity_growth_annualized_pct"), "oos_n"].min()),
            MIN_TRAIN,
        ),
        "",
        "## Model",
        "",
        "For each outcome and slope, fit `growth_(t+1) = α + β × slope_t "
        "+ ε_(t+1)`. "
        "Report HAC (one-quarter lag) inference and expanding-window "
        "out-of-sample RMSE/R² versus a training-mean baseline and a "
        "prior-growth baseline. These small-sample regressions test "
        "association/predictive value; they do not identify causal growth "
        "effects.",
        "",
        "## Results",
        "",
        "| Outcome | Predictor | N | β | HAC 95% CI | p | R² | OOS RMSE | Mean baseline RMSE | AR(1) baseline RMSE | OOS R² vs mean |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for row in result_frame.itertuples(index=False):
        lines.append(
            "| {} | {} | {} | {:.3f} | [{:.3f}, {:.3f}] | {:.3f} | {:.3f} | "
            "{:.3f} | {:.3f} | {:.3f} | {:.3f} |".format(
                row.target_label,
                row.predictor,
                row.n_in_sample,
                row.beta,
                row.beta_ci_low,
                row.beta_ci_high,
                row.p_value,
                row.r_squared,
                row.oos_rmse,
                row.mean_baseline_rmse,
                row.ar1_baseline_rmse,
                row.oos_r2_vs_mean,
            )
        )
    lines.extend(
        [
            "",
            "## Answer",
            "",
            conclusion,
            "",
            "The nominal-GDP outcome may reflect inflation compensation as "
            "well as real activity; a positive association would not show "
            "that the real curve predicts real growth specifically. The "
            "sample and six-quarter test window are short, and the slope "
            "variants are correlated and tested separately. The productivity "
            "regressions provide a secondary comparison but do not replace "
            "vintage-based real-GDP, industrial-production, employment, or "
            "recession forecasting tests.",
            "",
            "## Reproduction",
            "",
            "Run `python real_curve_growth_predictability.py`. It writes "
            "`real_curve_growth_quarterly.csv`, `predictive_growth_results.csv`, "
            "and `predictive_growth_forecasts.csv`.",
            "",
        ]
    )
    (ROOT / "real_curve_growth_predictability.md").write_text(
        "\n".join(lines), encoding="utf-8"
    )
    print(conclusion)
    print(
        result_frame[
            [
                "target_label",
                "predictor",
                "n_in_sample",
                "beta",
                "p_value",
                "oos_rmse",
                "mean_baseline_rmse",
            ]
        ].to_string(index=False)
    )


if __name__ == "__main__":
    main()
