"""Audit the ability to test the 2021 DFII30 methodology change."""

from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import levene, ttest_ind


ROOT = Path(__file__).resolve().parent
TASKS = ROOT.parent
SPLIT = pd.Timestamp("2021-01-01")


def read_series(path: Path, label: str) -> pd.Series:
    frame = pd.read_csv(path)
    frame["date"] = pd.to_datetime(frame["period"], errors="coerce")
    frame["value"] = pd.to_numeric(frame["value"], errors="coerce")
    frame = frame.dropna(subset=["date", "value"]).sort_values("date")
    return frame.set_index("date")["value"].rename(label)


def main() -> None:
    tips30 = read_series(TASKS / "TASK001" / "TIPS30Y.csv", "tips30y")
    changes = tips30.diff().dropna()
    before = changes.loc[changes.index < SPLIT]
    after = changes.loc[changes.index >= SPLIT]
    yields_before = tips30.loc[tips30.index < SPLIT]
    yields_after = tips30.loc[tips30.index >= SPLIT]
    mean_test = ttest_ind(before, after, equal_var=False)
    variance_test = levene(before, after, center="median")

    summary = pd.DataFrame(
        [
            {
                "period": "Before 2021 (not a methodology counterfactual)",
                "n_yield_levels": len(yields_before),
                "n_daily_changes": len(before),
                "mean_yield_pct": yields_before.mean(),
                "sd_daily_change_pp": before.std(),
                "mean_abs_daily_change_pp": before.abs().mean(),
            },
            {
                "period": "2021 onward (not a methodology counterfactual)",
                "n_yield_levels": len(yields_after),
                "n_daily_changes": len(after),
                "mean_yield_pct": yields_after.mean(),
                "sd_daily_change_pp": after.std(),
                "mean_abs_daily_change_pp": after.abs().mean(),
            },
        ]
    )
    summary.to_csv(ROOT / "methodology_period_summary.csv", index=False)

    other_tips = {
        tenor: read_series(TASKS / "TASK001" / "TIPS{}Y.csv".format(tenor), "tips{}y".format(tenor))
        for tenor in (5, 7, 10)
    }
    overlap_dates = set(tips30.index)
    for series in other_tips.values():
        overlap_dates.intersection_update(series.index)
    overlap_n = len(overlap_dates)
    alternative_files = [
        path
        for path in TASKS.rglob("*.csv")
        if "fii30" in path.name.lower() or "dfii30" in path.name.lower()
    ]
    vintage_files = [
        path
        for path in TASKS.rglob("*")
        if path.is_file()
        and ROOT not in path.parents
        and path.suffix.lower() in {".csv", ".xlsx", ".parquet"}
        and any(token in path.name.lower() for token in ("vintage", "methodology"))
    ]

    lines = [
        "# TASK011 — Did the 2021 DFII30 methodology change affect derived features?",
        "",
        "## Answer",
        "",
        "The effect of the 2021 methodology change on DFII30-derived features "
        "is **not identified by the available files**. There is one 30Y TIPS "
        "series, not a before/after pair of old- and new-method measurements "
        "or historical data vintages. No FII30 alternative series was found "
        "({}), and no methodology/vintage file was found ({}).".format(
            len(alternative_files), len(vintage_files)
        ),
        "",
        "The supplied TIPS30Y series starts {} and runs through {}. It can "
        "support a descriptive pre/post-2021 comparison, but an economic "
        "regime shift cannot be distinguished from a measurement-method "
        "change with this single observed series.".format(
            tips30.index.min().date(), tips30.index.max().date()
        ),
        "",
        "## Descriptive pre/post comparison",
        "",
        "| Period | Yield observations | Daily changes | Mean yield (%) | SD daily change (pp) | Mean absolute daily change (pp) |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for row in summary.itertuples(index=False):
        lines.append(
            "| {} | {} | {} | {:.3f} | {:.4f} | {:.4f} |".format(
                row.period,
                row.n_yield_levels,
                row.n_daily_changes,
                row.mean_yield_pct,
                row.sd_daily_change_pp,
                row.mean_abs_daily_change_pp,
            )
        )
    mean_p = (
        "p < 0.001"
        if mean_test.pvalue < 0.001
        else "p = {:.3f}".format(mean_test.pvalue)
    )
    variance_p = (
        "p < 0.001"
        if variance_test.pvalue < 0.001
        else "p = {:.3f}".format(variance_test.pvalue)
    )
    lines.extend(
        [
            "",
            "For context only, Welch's test on the pre/post mean daily change "
            "has {}; Levene's test on change variance has {}. "
            "Neither test identifies a methodology effect because the "
            "post-2021 sample also contains different macroeconomic regimes "
            "and the exact implementation date is not supplied.".format(
                mean_p, variance_p
            ),
            "",
            "TIPS5Y/7Y/10Y series begin on {}. Their common overlap with "
            "TIPS30Y is {} observations, so no pre-2021 multi-tenor slope or "
            "curve-feature comparison can be constructed from these files."
            .format(min(series.index.min() for series in other_tips.values()).date(), overlap_n),
            "",
            "## Required identification design",
            "",
            "Obtain old-method and new-method DFII30/FII30 values on common "
            "dates, the exact methodology effective date, historical "
            "vintages, and related tenor series under both definitions. "
            "Compare level, daily change, slope, and rolling-statistic "
            "differences on the overlap; test discontinuities at the dated "
            "change while controlling for contemporaneous curve changes. "
            "Use a matched-tenor series as a placebo and quantify revisions "
            "rather than attributing an ordinary yield break to the "
            "methodology.",
            "",
            "## Conclusion",
            "",
            "The available data show pre/post-2021 yield behavior, not the "
            "counterfactual effect of a measurement-method change. It is "
            "therefore not possible to say whether the change materially "
            "affected DFII30-derived features or historical comparability.",
            "",
            "## Reproduction",
            "",
            "Run `python methodology_change_test.py`. It writes "
            "`methodology_period_summary.csv`.",
            "",
        ]
    )
    (ROOT / "methodology_change_test.md").write_text(
        "\n".join(lines), encoding="utf-8"
    )
    print("TIPS30Y pre/post n changes: {} / {}; Welch p={:.4f}; Levene p={:.4f}".format(
        len(before), len(after), mean_test.pvalue, variance_test.pvalue
    ))


if __name__ == "__main__":
    main()
