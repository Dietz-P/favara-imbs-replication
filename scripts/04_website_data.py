"""
Extra aggregates for the website (PS4), from the public FHFA county house price index only.

Output: dashboard/data/fhfa_state_year.csv
  state, year, median_growth (median annual % change across the state's counties), n_counties
  plus one row per year with state == "US" (median across all counties).
Years 1990-2012, so the site can show the boom before and the bust after the paper's sample (1994-2005).
These are descriptive numbers for context; no regression is run here.
"""
import pandas as pd

from config import DASHBOARD_DATA, RAW

FHFA_FILE = RAW / "hpi_at_bdl_county.xlsx"
YEARS = (1990, 2012)


def main():
    raw = pd.read_excel(FHFA_FILE, header=None, skiprows=6,
                        names=["state", "county", "fips", "year", "change", "hpi", "hpi90", "hpi00"])
    df = raw.assign(change=pd.to_numeric(raw["change"], errors="coerce"),
                    year=pd.to_numeric(raw["year"], errors="coerce"))
    df = df.dropna(subset=["change", "year"])
    df = df[df["year"].between(*YEARS)].astype({"year": int})

    by_state = (df.groupby(["state", "year"])["change"]
                  .agg(median_growth="median", n_counties="size").reset_index())
    us = (df.groupby("year")["change"].agg(median_growth="median", n_counties="size")
            .reset_index().assign(state="US"))
    out = pd.concat([by_state, us], ignore_index=True)
    out["median_growth"] = out["median_growth"].round(2)
    out.to_csv(DASHBOARD_DATA / "fhfa_state_year.csv", index=False)
    print(f"fhfa_state_year.csv: {len(out)} rows, {out['state'].nunique() - 1} states, years {YEARS}")


if __name__ == "__main__":
    main()
