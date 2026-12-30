"""Audit sector/industry data for real-rate sensitivity analysis."""

from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parent
TASKS = ROOT.parent


def main() -> None:
    candidates = list(TASKS.rglob("*"))
    equity_files = [
        path
        for path in candidates
        if path.is_file()
        and path.suffix.lower() in {".csv", ".xlsx", ".parquet"}
        and any(
            token in path.name.lower()
            for token in (
                "sector_return",
                "industry_return",
                "sector_price",
                "industry_price",
                "total_return",
            )
        )
    ]
    company_path = TASKS / "TASK007" / "financial-dataset.csv"
    companies = pd.read_csv(company_path) if company_path.exists() else pd.DataFrame()
    ticker_count = int(companies["ticker"].nunique()) if "ticker" in companies else 0
    sector_counts = (
        companies.drop_duplicates("ticker").groupby("sector")["ticker"].nunique()
        if {"ticker", "sector"}.issubset(companies.columns)
        else pd.Series(dtype=int)
    )

    lines = [
        "# TASK003 — Conditional real-rate sensitivity by equity sector",
        "",
        "## Research question",
        "",
        "**Which equity industries exhibit the greatest conditional sensitivity to real-rate shocks?**",
        "",
        "## Result",
        "",
        "The requested sector-return model is **not estimable from the data "
        "currently in `TASKS`**. There are no sector or industry total-return "
        "series, broad-equity returns, or earnings/cash-flow data. "
        "`financial-dataset.csv` contains {} quarterly rows but only {} "
        "distinct ticker(s); its sector label is not a sector portfolio "
        "return series.".format(len(companies), ticker_count),
        "",
        "Candidate files with a sector/equity/return name were found: {}."
        .format(", ".join(str(path.relative_to(TASKS)) for path in equity_files) or "none"),
        "",
        "Available company-sector coverage (not sector return evidence):",
        "",
        "| Companies | Sector |",
        "|---:|---|",
    ]
    if sector_counts.empty:
        lines.append("| 0 | Not available |")
    else:
        for sector, count in sector_counts.items():
            lines.append("| {} | {} |".format(int(count), sector))

    lines.extend(
        [
            "",
            "## Model to run when return data are supplied",
            "",
            "Estimate sector-specific monthly factor regressions:",
            "",
            "`R_sector,t = α + β_real Δy_real,t + β_BE Δbreakeven_t "
            "+ β_mkt R_market,t + β_credit Δcredit_spread_t + ε_t`",
            "",
            "Use HAC errors, rolling coefficients, and pre-defined growth, "
            "inflation, and liquidity-regime interactions. Compare sector "
            "betas to the broad market and report confidence intervals; "
            "do not equate a yield beta with a causal industry effect. "
            "The necessary return series are absent, so this module does not "
            "emit invented betas or rankings.",
            "",
            "## Conclusion and required data",
            "",
            "No industry can be credibly ranked by real-rate sensitivity "
            "with a single company's accounting history. Provide monthly "
            "total returns by sector/industry, a broad-market return, "
            "inflation-compensation changes, credit spreads, and earnings "
            "or cash-flow controls to estimate the requested conditional "
            "model.",
            "",
        ]
    )
    (ROOT / "sector_real_rate_sensitivity.md").write_text(
        "\n".join(lines), encoding="utf-8"
    )
    pd.DataFrame(
        [{"sector": sector, "companies": int(count)} for sector, count in sector_counts.items()]
    ).to_csv(ROOT / "available_sector_coverage.csv", index=False)
    print("Wrote sector_real_rate_sensitivity.md and available_sector_coverage.csv")


if __name__ == "__main__":
    main()
