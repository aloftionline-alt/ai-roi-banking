"""Chart functions. Each saves a PNG to results/charts/."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from config import CHARTS, TABLES
from model import A, BASE, HORIZON, PROGRAMS, simulate

COLORS = {"Bolt-on tools": "#c0504d", "Workflow redesign": "#2e7d5b"}
SRC = "Sources: McKinsey Global Banking Annual Review 2026 (AI dividend); Citizens Financial Group 3Q26 results"


def _save(fig, name):
    fig.text(0.01, 0.005, SRC, fontsize=6.5, color="#666")
    fig.tight_layout(rect=(0, 0.02, 1, 1))
    fig.savefig(CHARTS / name, dpi=150)
    plt.close(fig)


def npv_distribution(sims):
    fig, ax = plt.subplots(figsize=(9, 5))
    for ap, s in sims.items():
        ax.hist(s["port"], bins=60, alpha=0.6, color=COLORS[ap],
                label=f"{ap} (mean ${s['port'].mean():,.0f}M, P(loss) {(s['port'] < 0).mean():.0%})")
    ax.axvline(0, color="black", lw=1)
    ax.set_xlabel("Portfolio 5-year NPV ($M)"); ax.set_ylabel("Simulations")
    ax.set_title("Same five AI programs, different deployment approach")
    ax.legend()
    _save(fig, "1_npv_distribution.png")


def cumulative_cash(sims):
    fig, ax = plt.subplots(figsize=(9, 5))
    m = np.arange(1, HORIZON + 1)
    for ap, s in sims.items():
        lo, med, hi = np.percentile(s["cum"], [10, 50, 90], axis=0)
        pb = np.nanmedian(s["payback"])
        lab = f"{ap} (median payback: month {pb:.0f})" if not np.isnan(pb) else f"{ap} (no payback in horizon)"
        ax.plot(m, med, color=COLORS[ap], lw=2, label=lab)
        ax.fill_between(m, lo, hi, color=COLORS[ap], alpha=0.15)
    ax.axhline(0, color="black", lw=1)
    ax.set_xlabel("Month"); ax.set_ylabel("Cumulative net cash flow ($M)")
    ax.set_title("Cumulative cash flow (median, 10th-90th percentile band)")
    ax.legend()
    _save(fig, "2_cumulative_cash_flow.png")


def program_npv(sims):
    names = list(PROGRAMS["program"])
    x = np.arange(len(names)); w = 0.38
    fig, ax = plt.subplots(figsize=(10, 5.5))
    for i, (ap, s) in enumerate(sims.items()):
        vals = [s["npv"][n].mean() for n in names]
        ploss = [(s["npv"][n] < 0).mean() for n in names]
        bars = ax.bar(x + (i - 0.5) * w, vals, w, color=COLORS[ap], label=ap)
        for b, v, pl in zip(bars, vals, ploss):
            ax.text(b.get_x() + b.get_width() / 2, v + (2 if v >= 0 else -6), f"{pl:.0%}",
                    ha="center", fontsize=7)
    ax.axhline(0, color="black", lw=1)
    ax.set_xticks(x); ax.set_xticklabels([n.replace("_", "\n") for n in names], fontsize=8)
    ax.set_ylabel("Expected 5-yr NPV ($M)")
    ax.set_title("Expected NPV by program (labels = probability of negative NPV)")
    ax.legend()
    _save(fig, "3_program_npv.png")


def tornado():
    base = sum(v.mean() for v in simulate("Workflow redesign")[0].values())
    tests = {
        "Reported benefit size (±20%)":      ("benefit_scale", 0.8, 1.2),
        "Reported-to-realized (-20%/+10%)":  ("realized_scale", 0.8, 1.1),
        "Build cost (+30% / -20%)":          ("build_scale", 1.3, 0.8),
        "Success probability (-10/+10 pt)":  ("p_shift", -0.10, 0.10),
        "Run cost share (20% / 5%)":         ("run_share", 0.20, 0.05),
        "Discount rate (12% / 8%)":          ("discount", 0.12, 0.08),
    }
    bars = []
    for lab, (k, bad, good) in tests.items():
        lo = sum(v.mean() for v in simulate("Workflow redesign", ov={k: bad})[0].values()) - base
        hi = sum(v.mean() for v in simulate("Workflow redesign", ov={k: good})[0].values()) - base
        bars.append((lab, lo, hi))
    bars.sort(key=lambda b: abs(b[2] - b[1]))
    fig, ax = plt.subplots(figsize=(9, 5))
    for i, (_, lo, hi) in enumerate(bars):
        ax.barh(i, lo, color="#c0504d"); ax.barh(i, hi, color="#2e7d5b")
    ax.set_yticks(range(len(bars))); ax.set_yticklabels([b[0] for b in bars])
    ax.axvline(0, color="black", lw=1)
    ax.set_xlabel(f"Change in expected portfolio NPV vs base (${base:,.0f}M)")
    ax.set_title("What drives ROI? Sensitivity, workflow-redesign approach")
    _save(fig, "4_sensitivity_tornado.png")
    return bars


def rotce_impact(sims):
    base = BASE["rotce_reported"] * 100
    labels = ["CFG 3Q26\nreported"] + list(sims)
    vals = [base] + [base + s["rotce_bps"].mean() / 100 for s in sims.values()]
    cols = ["#888"] + [COLORS[a] for a in sims]
    fig, ax = plt.subplots(figsize=(7, 5))
    ax.bar(labels, vals, color=cols)
    for i, v in enumerate(vals):
        ax.text(i, v + 0.01, f"{v:.2f}%", ha="center")
    ax.set_ylim(base - 0.3, max(vals) + 0.3)
    ax.set_ylabel("ROTCE (%)")
    ax.set_title("Illustrative year-3 ROTCE with this 5-program portfolio\n(Citizens' real 3Q26 ROTCE as baseline)")
    _save(fig, "5_rotce_impact.png")


def breakeven():
    ks = np.linspace(0.1, 1.0, 19)
    fig, ax = plt.subplots(figsize=(9, 5))
    out = {}
    for bm, ls in [(0.5, ":"), (0.7, "-"), (1.0, "--")]:
        ys = [sum(v.mean() for v in simulate("Bolt-on tools", ov={"bolt_rel": k, "bolt_build_mult": bm})[0].values())
              for k in ks]
        ax.plot(ks * 100, ys, ls=ls, color="#444", label=f"Bolt-on build cost = {bm:.1f}x redesign")
        idx = np.where(np.diff(np.sign(ys)) > 0)[0]
        out[bm] = float(np.interp(0, ys[idx[0]:idx[0] + 2], ks[idx[0]:idx[0] + 2]) * 100) if len(idx) else None
    ax.axhline(0, color="black", lw=1)
    ax.axvspan(A["bolt_on_rel_capture_low"] * 100, A["bolt_on_rel_capture_high"] * 100,
               color="#c0504d", alpha=0.2, label="Observed range (10-15% vs 40% gain)")
    ax.set_xlabel("Bolt-on benefit as % of redesign benefit")
    ax.set_ylabel("Expected portfolio NPV ($M)")
    ax.set_title("How much must a bolt-on rollout capture to break even?")
    ax.legend()
    _save(fig, "6_bolt_on_breakeven.png")
    return out
