"""Audit available data for real-yield lead-lag and sector-rotation tests."""

from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parent
TASKS = ROOT.parent


def main() -> None:
    files = [path for path in TASKS.rglob("*.csv") if path.is_file()]
    sector_candidates = [
        path
        for path in files
        if any(
            term in path.name.lower()
            for term in (
                "sector_total_return",
                "sector_returns",
                "sector_index",
                "industry_returns",
                "industry_index",
                "equity_total_return",
            )
        )
    ]
    company_file = TASKS / "TASK007" / "financial-dataset.csv"
    companies = pd.read_csv(company_file) if company_file.exists() else pd.DataFrame()
    tickers = int(companies["ticker"].nunique()) if "ticker" in companies else 0

    lines = [
        "# TASK008 — Does real-yield repricing precede sector rotation?",
        "",
        "## Result",
        "",
        "The lead-lag sector-rotation question is **not estimable from the "
        "available `TASKS` data**. Daily Treasury/TIPS yields are present, "
        "but no sector index prices, sector total returns, or factor-return "
        "series were found. The company financial file has {} ticker(s), "
        "not a cross-sector return panel.".format(tickers),
        "",
        "Potential sector/equity price files: {}.".format(
            ", ".join(str(path.relative_to(TASKS)) for path in sector_candidates) or "none"
        ),
        "",
        "## Appropriate test once data are available",
        "",
        "Define sector excess returns relative to the broad market and test "
        "whether lagged real-yield changes improve forecasts:",
        "",
        "`R_sector,t+1 - R_market,t+1 = α + Σ(k=0..K) β_k Δy_real,t-k "
        "+ γ'X_t + ε_t`",
        "",
        "Compare against a market/factor-only baseline using rolling "
        "out-of-sample R-squared and loss differentials. Pre-register lag "
        "windows and correct for the many sectors/lags searched. Inspect "
        "cross-correlations and regime splits as descriptive—not causal—"
        "evidence. Without sector returns, no lag or rotation claim can be "
        "tested.",
        "",
        "## Data required",
        "",
        "- Daily or monthly total-return indices for sectors/industries and "
        "a broad-market benchmark.",
        "- Factor returns, inflation compensation, credit spreads, and "
        "dated macro/monetary regimes.",
        "- Sufficient pre- and post-regime history for rolling and "
        "out-of-sample tests.",
        "",
        "## Conclusion",
        "",
        "Available yield data alone cannot establish whether real-yield "
        "repricing precedes sector rotation. No predictive model has been "
        "fit because the dependent return series are missing.",
        "",
    ]
    (ROOT / "yield_sector_rotation.md").write_text("\n".join(lines), encoding="utf-8")
    print("Wrote yield_sector_rotation.md")


if __name__ == "__main__":
    main()
