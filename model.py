"""Monte Carlo model: AI program portfolio under two deployment approaches.

Approaches
  redesign : benefits as reported in McKinsey's case studies (banks that redesigned work)
  bolt_on  : same programs deployed as tools without redesign; benefits scaled by the
             copilot-vs-redesign ratio from the same global bank case (10-15% vs >=40%)
"""
import numpy as np
from config import load_assumptions, load_baseline, load_programs

A = load_assumptions()
BASE = load_baseline()
PROGRAMS = load_programs()
HORIZON = int(A["horizon_months"])
APPROACHES = ("Bolt-on tools", "Workflow redesign")


def simulate(approach, programs=None, ov=None, n=None, seed=None):
    """Return (per-program NPV dict, portfolio monthly cash flows [n x HORIZON], discount factors).

    ov = optional overrides for sensitivity: benefit_scale, build_scale, p_shift, realized_scale,
         run_share (fixed), discount, bolt_rel (fixed bolt-on relative capture), bolt_build_mult
    """
    ov = ov or {}
    programs = PROGRAMS if programs is None else programs
    n = int(n or A["n_sims"])
    rng = np.random.default_rng(int(seed if seed is not None else A["seed"]))
    t = np.arange(1, HORIZON + 1)
    disc_rate = ov.get("discount", A["discount_rate"])
    disc = (1 + disc_rate) ** (-t / 12)

    npv, cf_total = {}, np.zeros((n, HORIZON))
    for _, r in programs.iterrows():
        b_m, ramp = int(r.build_months), float(r.ramp_months)
        p = np.clip(A["p_success"] + ov.get("p_shift", 0.0), 0.05, 0.99)
        success = rng.random(n) < p
        realized = np.clip(rng.beta(A["realized_vs_reported_alpha"], A["realized_vs_reported_beta"], n)
                           * ov.get("realized_scale", 1.0), 0, 1.2)
        noise = rng.lognormal(0, A["benefit_lognormal_sigma"], n)
        gross = r.annual_gross_benefit_usd_m * ov.get("benefit_scale", 1.0) * realized * noise

        build = r.build_usd_m * ov.get("build_scale", 1.0) * rng.lognormal(
            A["build_overrun_mu"], A["build_overrun_sigma"], n)

        if approach == "Bolt-on tools":
            rel = ov.get("bolt_rel", rng.triangular(
                A["bolt_on_rel_capture_low"], A["bolt_on_rel_capture_mode"], A["bolt_on_rel_capture_high"], n))
            gross = gross * rel
            build = build * ov.get("bolt_build_mult", A["bolt_on_build_multiplier"])

        run_share = ov.get("run_share", rng.triangular(
            A["run_share_low"], A["run_share_mode"], A["run_share_high"], n))
        ramp_frac = np.clip((t - b_m) / ramp, 0, 1)

        benefit_m = (gross / 12)[:, None] * ramp_frac[None, :] * success[:, None]
        run_m = benefit_m * np.asarray(run_share).reshape(-1, 1) if np.ndim(run_share) else benefit_m * run_share
        build_m = np.where(t <= b_m, 1.0 / b_m, 0.0)[None, :] * build[:, None]

        cf = benefit_m - run_m - build_m
        cf_total += cf
        npv[r["program"]] = (cf * disc).sum(axis=1)
    return npv, cf_total, disc


def portfolio_stats(npv, cf_total):
    port = sum(npv.values())
    cum = cf_total.cumsum(axis=1)
    payback = np.array([(np.argmax(c > 0) + 1) if (c > 0).any() else np.nan for c in cum])
    yr3_pretax = cf_total[:, 24:36].sum(axis=1)
    after_tax = yr3_pretax * (1 - BASE["effective_tax_rate"])
    return dict(
        port=port, cum=cum, payback=payback,
        roe_bps=after_tax / BASE["avg_common_equity"] * 1e4,
        rotce_bps=after_tax / BASE["avg_tangible_common_equity"] * 1e4,
        yr3_pct_opex=yr3_pretax / (BASE["noninterest_expense_q"] * 4),
    )
