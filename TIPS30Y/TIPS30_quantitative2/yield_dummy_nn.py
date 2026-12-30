"""Preprocess 30-year yields and test two yield-state experiments with an MLP.

Run from any directory with:
    python yield_dummy_nn.py

The script writes yield_dummy_preprocessed.csv and yield_dummy_nn_results.md
beside this module. Each yield level is the last available daily observation
in its month; the first monthly direction dummy is missing by definition.
"""

import argparse
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import LeaveOneOut
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from scipy.stats import fisher_exact


FEATURES = ["real_yield_dummy", "nominal_yield_dummy"]
MODEL_RANDOM_STATE = 42


def load_period_series(
    path: Path, name: str, frequency: str
) -> pd.DataFrame:
    """Read one long-format series and keep its last observation per period."""
    frame = pd.read_csv(path)
    required = {"period", "value"}
    missing = required.difference(frame.columns)
    if missing:
        raise ValueError(
            "{} is missing required columns: {}".format(path.name, sorted(missing))
        )
    if "series_id" in frame and frame["series_id"].dropna().nunique() > 1:
        raise ValueError(
            "{} contains multiple series_id values; select one series first.".format(
                path.name
            )
        )

    frame["observation_date"] = pd.to_datetime(frame["period"], errors="coerce")
    frame["level"] = pd.to_numeric(frame["value"], errors="coerce")
    if frame["observation_date"].isna().any():
        raise ValueError("{} contains invalid period dates.".format(path.name))
    if frame["level"].isna().any():
        raise ValueError("{} contains non-numeric or missing values.".format(path.name))

    frame["period_key"] = frame["observation_date"].dt.to_period(frequency)
    frame = frame.sort_values("observation_date")
    last_observation = frame.groupby("period_key", sort=True).tail(1)
    keyed = last_observation.set_index("period_key")[
        ["observation_date", "level"]
    ]
    complete_periods = pd.period_range(
        keyed.index.min(), keyed.index.max(), freq=frequency, name="period_key"
    )
    keyed = keyed.reindex(complete_periods).reset_index()
    keyed = keyed.rename(
        columns={
            "period_key": "month" if frequency == "M" else "quarter",
            "observation_date": name + "_observation_date",
            "level": name + "_level",
        }
    )
    return keyed


def add_yield_dummies(frame: pd.DataFrame, name: str) -> pd.DataFrame:
    level_column = name + "_yield_level"
    dummy_column = name + "_yield_dummy"
    if level_column not in frame:
        level_column = name + "_level"
        dummy_column = name + "_dummy"

    levels = frame[level_column]
    difference = levels.diff()
    consecutive = frame["month"].map(lambda value: value.ordinal).diff().eq(1)
    dummy = np.sign(difference).where(consecutive & levels.notna())
    frame[dummy_column] = pd.array(dummy, dtype="Int8")
    return frame


def _nullable_binary(condition: pd.Series, valid: pd.Series) -> pd.Series:
    return condition.where(valid).astype("Int8")


def build_preprocessed_data(data_dir: Path) -> pd.DataFrame:
    real = load_period_series(data_dir / "real30Y.csv", "real_yield", "M")
    nominal = load_period_series(data_dir / "nominal30Y.csv", "nominal_yield", "M")
    cpi = load_period_series(data_dir / "CPI.csv", "cpi", "M")
    gdp = load_period_series(data_dir / "GDP.csv", "gdp", "Q")

    monthly = real.merge(nominal, on="month", how="outer").sort_values("month")
    monthly = add_yield_dummies(monthly, "real")
    monthly = add_yield_dummies(monthly, "nominal")
    monthly["month_end"] = monthly["month"].map(
        lambda value: value.to_timestamp(how="end").normalize()
    )

    cpi["cpi_yoy_inflation"] = cpi["cpi_level"].pct_change(12, fill_method=None)
    previous_cpi_yoy = cpi["cpi_yoy_inflation"].shift(1)
    cpi_target_valid = (
        cpi["cpi_yoy_inflation"].notna() & previous_cpi_yoy.notna()
    )
    cpi["inflation_accelerating"] = _nullable_binary(
        cpi["cpi_yoy_inflation"] > previous_cpi_yoy, cpi_target_valid
    )
    cpi["inflation_accelerating_next_month"] = cpi[
        "inflation_accelerating"
    ].shift(-1).astype("Int8")
    cpi = cpi[
        [
            "month",
            "cpi_observation_date",
            "cpi_level",
            "cpi_yoy_inflation",
            "inflation_accelerating",
            "inflation_accelerating_next_month",
        ]
    ]
    monthly = monthly.merge(cpi, on="month", how="left")

    gdp = gdp.sort_values("quarter")
    gdp["gdp_qoq_growth"] = gdp["gdp_level"].pct_change(fill_method=None)
    previous_growth = gdp["gdp_qoq_growth"].shift(1)
    gdp_target_valid = gdp["gdp_qoq_growth"].notna() & previous_growth.notna()
    gdp["gdp_growth_slowing"] = _nullable_binary(
        gdp["gdp_qoq_growth"] < previous_growth, gdp_target_valid
    )
    gdp["gdp_growth_slowing_next_quarter"] = gdp[
        "gdp_growth_slowing"
    ].shift(-1).astype("Int8")

    monthly["quarter"] = monthly["month"].map(lambda value: value.asfreq("Q"))
    gdp = gdp[
        [
            "quarter",
            "gdp_observation_date",
            "gdp_level",
            "gdp_qoq_growth",
            "gdp_growth_slowing",
            "gdp_growth_slowing_next_quarter",
        ]
    ]
    monthly = monthly.merge(gdp, on="quarter", how="left")
    quarter_end = monthly["month"].map(lambda value: value.month in (3, 6, 9, 12))
    gdp_columns = [
        "gdp_observation_date",
        "gdp_level",
        "gdp_qoq_growth",
        "gdp_growth_slowing",
        "gdp_growth_slowing_next_quarter",
    ]
    monthly.loc[~quarter_end, gdp_columns] = pd.NA
    return monthly.sort_values("month").reset_index(drop=True)


def build_model() -> Pipeline:
    return Pipeline(
        [
            ("scale", StandardScaler()),
            (
                "neural_net",
                MLPClassifier(
                    hidden_layer_sizes=(6,),
                    activation="tanh",
                    solver="lbfgs",
                    alpha=1.0,
                    max_iter=2000,
                    random_state=MODEL_RANDOM_STATE,
                ),
            ),
        ]
    )


def _positive_probability(model: Pipeline, features: pd.DataFrame) -> float:
    classifier = model.named_steps["neural_net"]
    probabilities = model.predict_proba(features)[0]
    positive_indices = np.flatnonzero(classifier.classes_ == 1)
    return float(probabilities[positive_indices[0]]) if len(positive_indices) else 0.0


def leave_one_out_predictions(
    data: pd.DataFrame, target_column: str
) -> pd.DataFrame:
    valid = data[FEATURES + [target_column]].dropna().copy()
    if len(valid) < 3:
        raise ValueError(
            "{} has fewer than three complete observations for leave-one-out "
            "validation.".format(target_column)
        )

    features = valid[FEATURES].astype(float)
    targets = valid[target_column].astype(int).to_numpy()
    predictions = np.empty(len(valid), dtype=int)
    probabilities = np.empty(len(valid), dtype=float)
    baseline_predictions = np.empty(len(valid), dtype=int)

    for train_indices, test_indices in LeaveOneOut().split(features):
        model = build_model()
        model.fit(features.iloc[train_indices], targets[train_indices])
        predictions[test_indices] = model.predict(features.iloc[test_indices]).astype(
            int
        )
        probabilities[test_indices] = _positive_probability(
            model, features.iloc[test_indices]
        )
        train_labels = targets[train_indices]
        counts = np.bincount(train_labels, minlength=2)
        baseline_predictions[test_indices] = int(counts[1] > counts[0])

    valid["actual"] = targets
    valid["loo_prediction"] = predictions
    valid["loo_probability"] = probabilities
    valid["baseline_prediction"] = baseline_predictions
    return valid


def _metric_value(value: Optional[float]) -> str:
    return "N/A" if value is None or not np.isfinite(value) else "{:.3f}".format(value)


def calculate_metrics(
    predictions: pd.DataFrame,
) -> Dict[str, Optional[float]]:
    actual = predictions["actual"].to_numpy(dtype=int)
    predicted = predictions["loo_prediction"].to_numpy(dtype=int)
    baseline = predictions["baseline_prediction"].to_numpy(dtype=int)
    probabilities = predictions["loo_probability"].to_numpy(dtype=float)

    balanced = None
    baseline_balanced = None
    auc = None
    if np.unique(actual).size == 2:
        balanced = float(balanced_accuracy_score(actual, predicted))
        baseline_balanced = float(balanced_accuracy_score(actual, baseline))
        auc = float(roc_auc_score(actual, probabilities))

    return {
        "n": float(len(actual)),
        "events": float(actual.sum()),
        "event_rate": float(actual.mean()),
        "accuracy": float(accuracy_score(actual, predicted)),
        "balanced_accuracy": balanced,
        "precision": float(precision_score(actual, predicted, zero_division=0)),
        "recall": float(recall_score(actual, predicted, zero_division=0)),
        "f1": float(f1_score(actual, predicted, zero_division=0)),
        "roc_auc": auc,
        "baseline_accuracy": float(accuracy_score(actual, baseline)),
        "baseline_balanced_accuracy": baseline_balanced,
    }


def experiment_report(
    predictions: pd.DataFrame,
    target_column: str,
    experiment_name: str,
    condition: Tuple[int, int],
) -> Tuple[List[str], bool]:
    condition_mask = (
        predictions["real_yield_dummy"].astype(int).eq(condition[0])
        & predictions["nominal_yield_dummy"].astype(int).eq(condition[1])
    )
    strict = predictions.loc[condition_mask]
    lines = [
        "### {}".format(experiment_name),
        "",
        "- Yield-state condition: real = {}, nominal = {}.".format(*condition),
        "- Eligible observations: {} total; {} match the strict condition.".format(
            len(predictions), len(strict)
        ),
    ]
    if strict.empty:
        lines.extend(
            [
                "- No matching observations are available, so this experiment "
                "cannot be assessed.",
                "",
            ]
        )
        return lines, False

    full_metrics = calculate_metrics(predictions)
    strict_metrics = calculate_metrics(strict)
    other = predictions.loc[~condition_mask]
    strict_events = int(strict["actual"].sum())
    other_events = int(other["actual"].sum())
    fisher_p = float(
        fisher_exact(
            [
                [strict_events, len(strict) - strict_events],
                [other_events, len(other) - other_events],
            ]
        ).pvalue
    )
    lines.extend(
        [
            "- Observed outcomes in strict condition: {} / {} ({:.1%}).".format(
                strict_events,
                int(strict_metrics["n"]),
                strict_metrics["event_rate"],
            ),
            "- Observed outcomes outside the condition: {} / {} ({:.1%}); "
            "two-sided Fisher exact p-value: {:.3f}.".format(
                other_events,
                len(other),
                other_events / len(other) if len(other) else float("nan"),
                fisher_p,
            ),
            "- Strict-condition LOOCV: accuracy {}, balanced accuracy {}, "
            "F1 {}.".format(
                _metric_value(strict_metrics["accuracy"]),
                _metric_value(strict_metrics["balanced_accuracy"]),
                _metric_value(strict_metrics["f1"]),
            ),
            "- Strict-condition majority baseline: accuracy {}, balanced "
            "accuracy {}.".format(
                _metric_value(strict_metrics["baseline_accuracy"]),
                _metric_value(strict_metrics["baseline_balanced_accuracy"]),
            ),
            "- All eligible rows LOOCV: accuracy {}, balanced accuracy {}, "
            "ROC AUC {}; majority-baseline accuracy {}.".format(
                _metric_value(full_metrics["accuracy"]),
                _metric_value(full_metrics["balanced_accuracy"]),
                _metric_value(full_metrics["roc_auc"]),
                _metric_value(full_metrics["baseline_accuracy"]),
            ),
        ]
    )

    has_discrimination = (
        len(strict) >= 5
        and fisher_p < 0.05
        and strict_metrics["accuracy"] > strict_metrics["baseline_accuracy"]
        and full_metrics["roc_auc"] is not None
        and full_metrics["roc_auc"] > 0.5
    )
    if has_discrimination:
        lines.append(
            "- Assessment: limited positive LOOCV indication under the stated "
            "screening rule; the small sample does not establish robust "
            "predictive power."
        )
    else:
        lines.append(
            "- Assessment: no reliable predictive power is demonstrated for "
            "this strict yield-dummy condition."
        )
    lines.append("")
    return lines, has_discrimination


def create_report(monthly: pd.DataFrame) -> str:
    cpi_data = monthly[
        FEATURES + ["inflation_accelerating_next_month"]
    ].dropna()
    gdp_data = monthly[
        ["month"] + FEATURES + ["gdp_growth_slowing_next_quarter"]
    ].dropna()
    gdp_data = gdp_data[
        gdp_data["month"].map(lambda value: value.month in (3, 6, 9, 12))
    ]

    inflation_predictions = leave_one_out_predictions(
        cpi_data, "inflation_accelerating_next_month"
    )
    growth_predictions = leave_one_out_predictions(
        gdp_data, "gdp_growth_slowing_next_quarter"
    )

    lines = [
        "# 30-Year Yield Dummy Neural-Network Assessment",
        "",
        "## Data and definitions",
        "",
        "- Real and nominal yields are reduced to the last available daily "
        "observation in each calendar month. The CSV retains each original "
        "yield level and its actual observation date.",
        "- The direction dummy is the sign of the month-to-month level change: "
        "`1` = rise, `0` = unchanged, `-1` = decrease. The first month (and "
        "any month following a data gap) is left missing.",
        "- Model inputs are only the real-yield and nominal-yield direction "
        "dummies. No CPI/GDP values or dates are model features.",
        "- Rising inflation is defined as an increase in year-over-year CPI "
        "inflation versus the prior month. A yield state predicts the "
        "following month's outcome.",
        "- Slowing growth is defined as real GDP quarter-over-quarter growth "
        "falling below its prior-quarter growth rate. Quarter-end yield "
        "dummies predict the following quarter's outcome; quarterly outcomes "
        "are not repeated across three monthly observations.",
        "",
        "## Validation",
        "",
        "Each target uses leave-one-out cross-validation (LOOCV). Every fold "
        "fits a `StandardScaler` and a one-hidden-layer `MLPClassifier` "
        "(`hidden_layer_sizes=(6,)`, `tanh`, `lbfgs`, `alpha=1.0`) on training "
        "rows only. The strict-condition metrics are measured only on held-out "
        "rows whose yield dummies match the specified pair. The majority "
        "baseline is recomputed from each fold's training labels.",
        "",
        "For a cautious screening indication, a strict experiment must have "
        "at least five matching observations, a two-sided Fisher exact "
        "association p-value below 0.05 versus non-matching periods, strict "
        "LOOCV accuracy above the fold-wise majority baseline, and full-sample "
        "LOOCV ROC AUC above 0.5. This conservative screening rule is not "
        "proof of causality or future performance.",
        "",
        "## Experiment results",
        "",
    ]
    inflation_lines, inflation_signal = experiment_report(
        inflation_predictions,
        "inflation_accelerating_next_month",
        "1. Rising inflation after real = 0 and nominal = 1",
        (0, 1),
    )
    growth_lines, growth_signal = experiment_report(
        growth_predictions,
        "gdp_growth_slowing_next_quarter",
        "2. Slowing growth after real = -1 and nominal = -1",
        (-1, -1),
    )
    lines.extend(inflation_lines)
    lines.extend(growth_lines)

    lines.extend(
        [
            "## Overall conclusion",
            "",
        ]
    )
    if inflation_signal:
        lines.append(
            "The real/nominal yield-dummy pair shows a limited LOOCV indication "
            "for next-month rising inflation under the strict `(0, 1)` pattern, "
            "but the result requires more data and chronological validation."
        )
    else:
        lines.append(
            "For these data and the stated next-month definition, the "
            "interplay of real and nominal yield **CAN NOT reliably predict** "
            "rising inflation using the strict `(real=0, nominal=1)` pattern."
        )
    if growth_signal:
        lines.append(
            "The real/nominal yield-dummy pair shows a limited LOOCV indication "
            "for next-quarter slowing growth under the strict `(-1, -1)` "
            "pattern, but the result requires more data and chronological "
            "validation."
        )
    else:
        lines.append(
            "For these data and the stated next-quarter definition, the "
            "interplay of real and nominal yield **CAN NOT reliably predict** "
            "slowing growth using the strict `(real=-1, nominal=-1)` pattern."
        )
    lines.extend(
        [
            "",
            "These conclusions are limited to this short sample and these "
            "definitions. LOOCV is not chronological or external validation; "
            "the pattern-specific sample sizes and outcome counts should be "
            "considered before drawing broader conclusions.",
            "",
        ]
    )
    return "\n".join(lines)


def _csv_ready(frame: pd.DataFrame) -> pd.DataFrame:
    output = frame.copy()
    output["month_end"] = output["month_end"].dt.strftime("%Y-%m-%d")
    output["month"] = output["month"].astype(str)
    output["quarter"] = output["quarter"].astype(str)
    for column in output.columns:
        if column.endswith("_observation_date"):
            output[column] = pd.to_datetime(output[column]).dt.strftime("%Y-%m-%d")
    return output


def run(data_dir: Path, output_dir: Path) -> Tuple[Path, Path]:
    monthly = build_preprocessed_data(data_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    csv_path = output_dir / "yield_dummy_preprocessed.csv"
    report_path = output_dir / "yield_dummy_nn_results.md"
    _csv_ready(monthly).to_csv(csv_path, index=False)
    report_path.write_text(create_report(monthly), encoding="utf-8")
    return csv_path, report_path


def main(argv: Optional[List[str]] = None) -> int:
    script_dir = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(
        description="Preprocess yield dummies and validate two neural-network experiments."
    )
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=script_dir,
        help="Directory containing real30Y.csv, nominal30Y.csv, CPI.csv, and GDP.csv",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=script_dir,
        help="Directory for the preprocessed CSV and Markdown report",
    )
    args = parser.parse_args(argv)
    try:
        csv_path, report_path = run(args.data_dir, args.output_dir)
    except (OSError, ValueError, KeyError) as exc:
        parser.error(str(exc))
    print("Preprocessed data: {}".format(csv_path))
    print("Assessment report: {}".format(report_path))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
