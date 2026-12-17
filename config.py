"""Paths and data loading. Every model input lives in data/*.csv with its source."""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
CHARTS = ROOT / "results" / "charts"
TABLES = ROOT / "results" / "tables"
for p in (CHARTS, TABLES):
    p.mkdir(parents=True, exist_ok=True)


def load_baseline() -> dict:
    df = pd.read_csv(DATA / "cfg_3q26_baseline.csv")
    return dict(zip(df["item"], df["value"]))


def load_assumptions() -> dict:
    df = pd.read_csv(DATA / "assumptions.csv")
    return dict(zip(df["name"], df["value"]))


def load_programs() -> pd.DataFrame:
    """Programs from McKinsey's cited bank cases.

    Annual gross benefit:
      - annual_savings_usd_m: used directly
      - roi_x: converted with McKinsey's 3-yr ROI definition,
        ROI = (2*N - build)/build  =>  N = (ROI + 1) * build / 2
        (N treated as gross annual benefit; run cost is modeled separately, so this is conservative)
    """
    df = pd.read_csv(DATA / "mckinsey_cases.csv")
    def benefit(r):
        if r["basis"] == "annual_savings_usd_m":
            return r["reported_value"]
        return (r["reported_value"] + 1) * r["build_usd_m"] / 2
    df["annual_gross_benefit_usd_m"] = df.apply(benefit, axis=1)
    df["reported_3yr_roi_x"] = (2 * df["annual_gross_benefit_usd_m"] - df["build_usd_m"]) / df["build_usd_m"]
    return df
