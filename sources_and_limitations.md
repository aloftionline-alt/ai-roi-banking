# Sources and Limitations

## Primary sources
| Source | Used for |
|---|---|
| McKinsey, *Global Banking Annual Review 2026: The AI Disruption Dividend* (Nov 2026) https://www.mckinsey.com/~/media/mckinsey/industries/financial%20services/our%20insights/global%20banking%20annual%20review%202026%20part%202/global-banking-annual-review-2026-the-ai-disruption-dividend.pdf | Case investments/returns, Exhibit 1 timing, copilot vs redesign gains, token cost share, adoption stats |
| Citizens Financial Group 3Q26 earnings release (Oct 16, 2026) https://investor.citizensbank.com/~/media/Files/C/CitizensBank-IR/3q26-earnings-press-release.pdf | Equity, tax rate, expense base, ROE/ROTCE for scale |

## Input types (see `data/` CSVs)
- **reported:** stated directly in a source
- **derived:** computed from reported numbers (for example, 10% / 40% = 25% relative capture)
- **assumption:** my judgment, no public figure; stress-tested where material

## Interpretation choices
1. McKinsey's ROI = (2 x annual impact - 2 x run cost - build) / build. For cases reported only as "Nx return," annual benefit is backed out as (N + 1) x build / 2, and treated as gross benefit. Run cost is then modeled again separately, so these cases are conservative.
2. Cases reporting annual savings (mainframe, controls) use that figure directly as gross benefit.
3. Bolt-on and redesign use the same timing. No public data supports a different ramp.
4. Run cost is modeled as a share of realized benefit (triangular 5% / 10% / 20%). Only the 20% upper bound is sourced.

## Known weak points
- Exhibit 1 values (build and ramp months by domain) came from PDF text extraction and should be verified against the chart.
- The bolt-on/redesign ratio comes from a single global bank's experience, not a sample.
- Five programs are not a representative bank-wide portfolio.

## Ideas to extend
- Add more McKinsey, BCG, or Bain cases as rows in `data/mckinsey_cases.csv`.
- Replace Citizens with another bank's filings by editing `data/cfg_3q26_baseline.csv`.
- Model program interdependence (shared data foundations).
