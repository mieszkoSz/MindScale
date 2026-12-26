"""Audit available data for estimating Treasury duration-supply effects."""

from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parent
TASKS = ROOT.parent


def read_yield(name: str) -> pd.Series:
    path = TASKS / "TASK001" / name
    frame = pd.read_csv(path)
    frame["period"] = pd.to_datetime(frame["period"], errors="coerce")
    frame["value"] = pd.to_numeric(frame["value"], errors="coerce")
    frame = frame.dropna(subset=["period", "value"]).sort_values("period")
    return frame.set_index("period")["value"]


def main() -> None:
    ust30 = read_yield("UST30Y.csv")
    tips30 = read_yield("TIPS30Y.csv")
    shared = pd.concat(
        [ust30.rename("ust30"), tips30.rename("tips30")], axis=1, join="inner"
    ).dropna()
    changes = shared.diff().dropna()

    required = [
        "Treasury auction announcements and results",
        "issuance by maturity / net duration supply",
        "buybacks and maturity schedules",
        "investor holdings or demand",
        "dated macro and monetary-policy announcement controls",
    ]
    report = [
        "# TASK002 — Treasury duration supply and DFII30",
        "",
        "## Research question",
        "",
        "**How sensitive is the 30-year real Treasury yield to Treasury duration issuance?**",
        "",
        "## Result",
        "",
        "This effect is **not estimable from the files currently in `TASKS`**. "
        "The folder contains Treasury and TIPS yield knots, but no auction "
        "announcement/result dates, maturity-level issuance, buyback data, "
        "net duration supply, or investor holdings. Yield movements alone "
        "cannot identify an issuance effect: monetary, inflation, growth, "
        "and risk-premium shocks move yields at the same time.",
        "",
        "Available 30Y yield data overlap on {} daily dates ({} to {}). "
        "Over this overlap, the 30Y Treasury yield changed by {:.3f} "
        "percentage points and the 30Y TIPS yield changed by {:.3f} "
        "percentage points. These are descriptive market moves, not an "
        "estimate of a duration-supply coefficient.".format(
            len(shared),
            shared.index.min().date(),
            shared.index.max().date(),
            shared["ust30"].iloc[-1] - shared["ust30"].iloc[0],
            shared["tips30"].iloc[-1] - shared["tips30"].iloc[0],
        ),
        "",
        "## Model specification required",
        "",
        "A suitable next step is an auction event study or local projection. "
        "For example, regress changes in 30Y real yields over pre-specified "
        "announcement windows on the unexpected component of auctioned "
        "duration, controlling for CPI/employment/FOMC surprises and market "
        "liquidity. A maturity-weighted supply measure should distinguish "
        "announced supply from market-expected supply. Use placebo dates, "
        "other tenors, and alternative windows as robustness checks.",
        "",
        "Essential missing inputs:",
        "",
    ]
    report.extend("- {}".format(item) for item in required)
    report.extend(
        [
            "",
            "## Conclusion",
            "",
            "No claim that issuance raises or lowers DFII30 is supported by "
            "the available yield-only data. Supplying auction/supply and "
            "announcement-control data is necessary before estimating the "
            "requested sensitivity. The descriptive observations are saved "
            "in `duration_supply_yields.csv`.",
            "",
        ]
    )
    shared.rename_axis("date").to_csv(ROOT / "duration_supply_yields.csv")
    (ROOT / "duration_supply_analysis.md").write_text(
        "\n".join(report), encoding="utf-8"
    )
    print("Wrote duration_supply_analysis.md and duration_supply_yields.csv")


if __name__ == "__main__":
    main()
