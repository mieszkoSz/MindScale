from __future__ import annotations

import json
import time
from pathlib import Path

import pandas as pd
import requests


DATA_DIR = Path(__file__).resolve().parent
UST1M_FILE = DATA_DIR / "UST_1M.csv"
OUTPUT_FILE = DATA_DIR / "us_large_company_cash_and_ust1m.csv"

USER_AGENT = "MindScale research contact@example.com"
HEADERS = {
    "User-Agent": USER_AGENT,
    "Accept": "application/json,text/plain,*/*",
    "Accept-Encoding": "gzip, deflate",
}

# Diversified large-U.S.-company universe for aggregate cash-and-investments.
TICKERS = [
    "AAPL", "MSFT", "NVDA", "GOOGL", "GOOG", "META", "AMZN", "TSLA",
    "JPM", "BAC", "WFC", "C", "GS", "MS",
    "XOM", "CVX", "COP",
    "NEE", "DUK", "SO",
    "UNH", "JNJ", "LLY", "MRK", "PFE", "ABBV",
    "PG", "KO", "PEP", "WMT", "COST",
    "HD", "LOW", "DIS", "NFLX",
    "MCD", "CAT", "GE", "BA", "RTX", "HON", "MMM",
]

CASH_TAGS = [
    "CashCashEquivalentsAndShortTermInvestments",
    "CashAndCashEquivalentsAtCarryingValue",
]


def download_json(url, timeout=60):
    response = requests.get(url, headers=HEADERS, timeout=timeout)
    response.raise_for_status()
    return response.json()


def get_ticker_cik_map():
    url = "https://www.sec.gov/files/company_tickers.json"
    mapping = download_json(url)
    return {
        str(row["ticker"]).upper(): int(row["cik_str"])
        for row in mapping.values()
    }


def choose_quarter_value(entries, quarter_end):
    candidates = []
    for entry in entries:
        if "end" not in entry or "val" not in entry:
            continue
        try:
            end = pd.Timestamp(entry["end"])
        except Exception:
            continue
        if end not in quarter_end:
            continue
        if entry.get("start") is not None:
            continue
        if entry.get("form") not in ("10-Q", "10-K"):
            continue
        candidates.append(entry)
    if not candidates:
        return None
    candidates.sort(
        key=lambda item: (
            pd.Timestamp(item.get("filed") or "1900-01-01"),
            str(item.get("accn") or ""),
        ),
        reverse=True,
    )
    value = candidates[0]["val"]
    return float(value) if value is not None else None


def extract_company_cash(companyfacts):
    facts = companyfacts.get("facts", {}).get("us-gaap", {})
    for tag in CASH_TAGS:
        tag_data = facts.get(tag)
        if not tag_data:
            continue
        entries = tag_data.get("units", {}).get("USD", [])
        if entries:
            yield tag, entries


def fetch_company_cash(ticker, cik):
    cik_padded = f"{cik:010d}"
    url = f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik_padded}.json"
    try:
        companyfacts = download_json(url)
    except requests.RequestException as exc:
        print(f"SKIP {ticker}: SEC request failed: {exc}")
        return None

    for tag, entries in extract_company_cash(companyfacts):
        usable = []
        for entry in entries:
            if "end" not in entry or "val" not in entry:
                continue
            if entry.get("start") is not None:
                continue
            if entry.get("form") not in ("10-Q", "10-K"):
                continue
            try:
                end = pd.Timestamp(entry["end"])
            except Exception:
                continue
            if end.year >= 2022 and end.year <= 2026:
                usable.append(entry)
        if usable:
            return ticker, tag, usable
    print(f"SKIP {ticker}: no usable cash/short-investment XBRL fact")
    return None


def build_corporate_cash():
    ticker_to_cik = get_ticker_cik_map()
    selected = [ticker for ticker in TICKERS if ticker in ticker_to_cik]
    if len(selected) < 30:
        raise RuntimeError(f"Only found {len(selected)} requested tickers in SEC ticker mapping")

    company_records = []
    quarters = pd.period_range("2022Q1", "2026Q3", freq="Q")
    quarter_end_dates = {quarter: quarter.end_time.normalize() for quarter in quarters}

    for ticker in selected:
        result = fetch_company_cash(ticker, ticker_to_cik[ticker])
        if result is None:
            continue
        ticker, tag, entries = result
        for quarter in quarters:
            end = quarter_end_dates[quarter]
            matching_ends = {
                end,
                end - pd.offsets.BDay(1),
                end - pd.offsets.BDay(2),
                end - pd.offsets.BDay(3),
            }
            value = choose_quarter_value(entries, matching_ends)
            if value is not None:
                company_records.append({
                    "ticker": ticker,
                    "quarter": str(quarter),
                    "cash_usd": value,
                    "cash_tag": tag,
                })
        time.sleep(0.12)

    if not company_records:
        raise RuntimeError("SEC companyfacts returned no usable cash observations")

    companies = pd.DataFrame(company_records)
    aggregate = (
        companies.groupby("quarter", as_index=False)
        .agg(
            aggregate_cash_usd=("cash_usd", "sum"),
            company_count=("ticker", "nunique"),
            median_cash_usd=("cash_usd", "median"),
        )
    )
    panel_output = DATA_DIR / "us_large_company_cash_panel.csv"
    companies.to_csv(panel_output, index=False)

    expected_quarters = {str(quarter) for quarter in quarters}
    available_by_ticker = (
        companies.groupby("ticker")["quarter"]
        .apply(lambda values: set(values.unique()))
    )
    fixed_tickers = [
        ticker
        for ticker, available in available_by_ticker.items()
        if available == expected_quarters
    ]
    fixed = (
        companies[companies["ticker"].isin(fixed_tickers)]
        .groupby("quarter", as_index=False)
        .agg(
            fixed_aggregate_cash_usd=("cash_usd", "sum"),
            fixed_company_count=("ticker", "nunique"),
        )
    )
    aggregate = aggregate.merge(fixed, on="quarter", how="left")

    ust = pd.read_csv(UST1M_FILE, parse_dates=["period"])
    ust["quarter"] = ust["period"].dt.to_period("Q")
    ust["UST_1M_pct"] = ust["value"].astype(float)
    quarter_yield = (
        ust.groupby("quarter", as_index=False)
        .agg(
            ust1m_quarter_average=("UST_1M_pct", "mean"),
            ust1m_quarter_end=("UST_1M_pct", "last"),
            ust1m_quarter_min=("UST_1M_pct", "min"),
            ust1m_quarter_max=("UST_1M_pct", "max"),
        )
    )
    quarter_yield["quarter"] = quarter_yield["quarter"].astype(str)

    output = aggregate.merge(quarter_yield, on="quarter", how="inner")
    output["aggregate_cash_change_usd"] = output["aggregate_cash_usd"].diff()
    output["aggregate_cash_change_pct"] = output["aggregate_cash_usd"].pct_change(fill_method=None) * 100
    output["ust1m_change_pp"] = output["ust1m_quarter_average"].diff()
    output["source"] = "SEC companyfacts XBRL; public U.S. company filings"
    output.to_csv(OUTPUT_FILE, index=False)
    print(f"Saved {len(output)} quarters and {output['company_count'].median():.0f} median firms to {OUTPUT_FILE}")
    return output


if __name__ == "__main__":
    build_corporate_cash()
