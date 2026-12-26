"""Audit data readiness for real- versus nominal-rate equity comparisons."""

from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parent
TASKS = ROOT.parent


def main() -> None:
    market_candidates = [
        path
        for path in TASKS.rglob("*")
        if path.is_file()
        and path.suffix.lower() in {".csv", ".xlsx", ".parquet"}
        and any(
            word in path.name.lower()
            for word in (
                "equity_return",
                "equity_price",
                "stock_return",
                "stock_price",
                "sector_return",
                "sp500",
                "market_return",
                "valuation_multiple",
            )
        )
    ]
    company_path = TASKS / "TASK007" / "financial-dataset.csv"
    company_data = pd.read_csv(company_path) if company_path.exists() else pd.DataFrame()
    tickers = int(company_data["ticker"].nunique()) if "ticker" in company_data else 0
    if "market_cap" in company_data:
        market_cap_coverage = int(company_data["market_cap"].notna().sum())
    else:
        market_cap_coverage = 0

    lines = [
        "# TASK009 — Are real-yield shocks more informative than nominal-yield shocks?",
        "",
        "## Result",
        "",
        "The comparison is **not estimable from the files in `TASKS`**. "
        "Treasury/TIPS yields permit construction of real-yield and "
        "breakeven-inflation shocks, but the folder contains no equity or "
        "sector returns, valuation multiples, earnings expectations, or "
        "market returns. The company file contains {} ticker(s) and "
        "{} market-cap observations.".format(tickers, market_cap_coverage),
        "",
        "Equity/valuation candidate files: {}.".format(
            ", ".join(str(path.relative_to(TASKS)) for path in market_candidates) or "none"
        ),
        "",
        "## Model specification once equity data are supplied",
        "",
        "Use the identity `Δ nominal yield = Δ real yield + Δ breakeven` "
        "to avoid treating highly collinear nominal, real, and inflation "
        "components as unrelated shocks. Estimate and compare:",
        "",
        "`R_equity,t = α + β_r Δy_real,t + β_be Δbreakeven_t "
        "+ β_mkt R_market,t + β_credit Δcredit_t + ε_t`",
        "",
        "Compare a real-rate-only model, nominal-yield-only model, and "
        "joint real/breakeven model with HAC inference and rolling "
        "out-of-sample loss. Check condition numbers and coefficient "
        "stability. Incremental predictive value is not proof that a "
        "yield component causes equity valuation changes.",
        "",
        "## Conclusion and required data",
        "",
        "No conclusion about relative equity-valuation information follows "
        "from Treasury yields alone. Provide broad and sector equity total "
        "returns, market capitalization or valuation multiples, earnings "
        "expectations, and factor/credit controls before estimating "
        "incremental explanatory or predictive power.",
        "",
    ]
    (ROOT / "real_vs_nominal_equity_shocks.md").write_text(
        "\n".join(lines), encoding="utf-8"
    )
    print("Wrote real_vs_nominal_equity_shocks.md")


if __name__ == "__main__":
    main()
