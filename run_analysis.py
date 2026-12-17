"""Run the full analysis. Usage (from repo root): python run_analysis.py"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent / "src"))

import numpy as np
import pandas as pd
import charts
from config import TABLES
from model import APPROACHES, BASE, PROGRAMS, portfolio_stats, simulate


def main():
    sims = {}
    for ap in APPROACHES:
        npv, cf, _ = simulate(ap)
        s = portfolio_stats(npv, cf); s["npv"] = npv
        sims[ap] = s

    rows = {}
    for ap, s in sims.items():
        rows[ap] = dict(
            expected_npv_usd_m=s["port"].mean(), p10_npv=np.percentile(s["port"], 10),
            p90_npv=np.percentile(s["port"], 90), prob_loss=(s["port"] < 0).mean(),
            median_payback_months=np.nanmedian(s["payback"]) if (~np.isnan(s["payback"])).any() else np.nan,
            pct_with_payback_in_horizon=(~np.isnan(s["payback"])).mean(),
            yr3_rotce_uplift_bps=s["rotce_bps"].mean(), yr3_roe_uplift_bps=s["roe_bps"].mean(),
            yr3_pct_of_noninterest_expense=s["yr3_pct_opex"].mean() * 100,
        )
    summary = pd.DataFrame(rows).T.round(2)
    summary.to_csv(TABLES / "portfolio_summary.csv")

    prog = []
    for ap, s in sims.items():
        for name, arr in s["npv"].items():
            prog.append(dict(approach=ap, program=name, expected_npv=arr.mean(), prob_loss=(arr < 0).mean()))
    pd.DataFrame(prog).round(3).to_csv(TABLES / "program_results.csv", index=False)

    # validation: reported cases vs McKinsey 52-case benchmark (2.9x)
    val = PROGRAMS[["program", "build_usd_m", "annual_gross_benefit_usd_m", "reported_3yr_roi_x"]].round(2)
    val.to_csv(TABLES / "case_validation.csv", index=False)

    charts.npv_distribution(sims); charts.cumulative_cash(sims); charts.program_npv(sims)
    bars = charts.tornado(); charts.rotce_impact(sims); be = charts.breakeven()

    print("PORTFOLIO SUMMARY"); print(summary.T.to_string())
    print("\nCASE CHECK (McKinsey 52-case average 3-yr ROI = 2.9x)"); print(val.to_string(index=False))
    print(f"mean of the 5 cited cases: {val.reported_3yr_roi_x.mean():.2f}x")
    print("\nBreak-even bolt-on capture (% of redesign benefit):", {k: (round(v, 1) if v else None) for k, v in be.items()})
    print("\nTop sensitivities (redesign):")
    for lab, lo, hi in sorted(bars, key=lambda b: -abs(b[2] - b[1]))[:3]:
        print(f"  {lab}: {lo:+.1f} / {hi:+.1f}")
    print(f"\nPortfolio build spend: ${PROGRAMS.build_usd_m.sum():.1f}M vs CFG annualized noninterest expense "
          f"${BASE['noninterest_expense_q'] * 4:,.0f}M")


if __name__ == "__main__":
    main()
