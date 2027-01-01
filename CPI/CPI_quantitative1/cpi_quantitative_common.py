from pathlib import Path

import pandas as pd


DATA_DIR = Path(__file__).resolve().parent


def read_monthly_core_cpi():
    frame = pd.read_csv(DATA_DIR / "CPI.csv", parse_dates=["period"])
    frame = frame.set_index(frame["period"].dt.to_period("M"))["value"].rename("core_cpi")
    frame = frame.groupby(level=0).last()
    data = frame.to_frame()
    data["core_cpi_yoy_pct"] = data["core_cpi"].pct_change(12) * 100
    data["core_cpi_mom_pct"] = data["core_cpi"].pct_change() * 100
    return data


def read_monthly_observation(filename, column):
    frame = pd.read_csv(
        DATA_DIR / filename,
        parse_dates=["observation_date"],
    )
    frame = frame[["observation_date", column]].dropna()
    series = frame.set_index("observation_date")[column].astype(float)
    series = series.groupby(series.index.to_period("M")).last()
    return series.rename(column)


def load_monthly_data():
    data = read_monthly_core_cpi()
    data = data.join(read_monthly_observation("DFF.csv", "DFF"), how="left")
    data = data.join(
        read_monthly_observation("MORTGAGE30US.csv", "MORTGAGE30US"),
        how="left",
    )
    sp500 = read_monthly_observation("SP500.csv", "SP500")
    data = data.join(sp500, how="left")

    data["mortgage_change"] = data["MORTGAGE30US"].diff()
    data["mortgage_yoy_change"] = data["MORTGAGE30US"].diff(12)
    data["sp500_return_pct"] = data["SP500"].pct_change(fill_method=None) * 100
    data["sp500_yoy_return_pct"] = data["SP500"].pct_change(12, fill_method=None) * 100
    data["core_cpi_change_pp"] = data["core_cpi_mom_pct"].diff()
    data["DFF_change"] = data["DFF"].diff()
    data["month"] = data.index.astype(str)
    return data
