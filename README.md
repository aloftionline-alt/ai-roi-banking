# AI ROI in Banking: A Data-Calibrated Monte Carlo Model

**Question:** McKinsey's 2026 State of AI survey found ~80% of respondents report individual productivity gains from AI, but only ~6% attribute a significant share of EBIT to it. Does *how* a bank deploys AI (bolt-on tools vs. redesigned workflows) explain the gap, and by how much?

This project simulates a five-program AI portfolio, with inputs taken from McKinsey's *Global Banking Annual Review 2026: The AI Disruption Dividend* (Nov 2026) and scaled against the real financials of **Citizens Financial Group (CFG), 3Q26**.

## Method

1. **Programs** are five real bank cases cited by McKinsey (build cost, reported return, domain timing): SDLC agents, mainframe modernization, controls automation, call-center resolution agents, call-intent classification. Total build spend: $89.6M.
2. **Redesign approach:** benefits as reported by those banks.
3. **Bolt-on approach:** same programs deployed as tools without redesign. Benefits are scaled by 25-37.5% (triangular, mode 31%), the ratio of a global bank's early copilot gains (10-15%) to its post-redesign gains (at least 40%), both from the McKinsey report.
4. **Monte Carlo** (5,000 runs): success/failure, reported-vs-realized benefit, build overruns, run cost up to McKinsey's cited 20% of labor cost, 10% discount rate, 5-year horizon.
5. **Scale check:** year-3 cash flows are converted to ROE/ROTCE basis points using CFG's actual 3Q26 equity, tax rate, and expense base.

Every input is in [`data/`](data) with its source and a type: *reported*, *derived*, or *assumption*. See [`docs/sources_and_limitations.md`](docs/sources_and_limitations.md).

## Results

| | Bolt-on tools | Workflow redesign |
|---|---|---|
| Expected 5-yr NPV | $8M | $141M |
| P(negative NPV) | 33% | 3% |
| Median payback | month 43 | month 26 |
| Year-3 ROTCE uplift (CFG base: 15.08%) | +12 bps | +38 bps |

![NPV distribution](results/charts/1_npv_distribution.png)

**Findings**

1. **Bolt-on rollouts don't destroy value, they leave most of it on the table.** Expected NPV is roughly +$8M versus +$141M for redesign, with a one-in-three chance of losing money.
2. **Bolt-on sits right at break-even.** It needs to capture about 28% of redesign benefits (20% to 40%, depending on assumed build cost) to break even. The observed range (25-37.5%) straddles that line ([chart](results/charts/6_bolt_on_breakeven.png)).
3. **The size of the prize is realistic but modest.** Year-3 net benefit from all five programs is about 1.3% of CFG's annualized noninterest expense ($5.6B), far below the 15-20% industry cost reduction McKinsey says AI could unlock. Closing that gap takes many more programs than those five.
4. **Benefit size and realization dominate the sensitivity analysis**, ahead of build cost and discount rate ([chart](results/charts/4_sensitivity_tornado.png)).

More charts are in [`results/charts/`](results/charts) and tables in [`results/tables/`](results/tables).

## Limitations (read before citing)

- **Selection bias:** McKinsey's cases are banks' *expected* returns from client interviews, not audited outcomes. The model haircuts them (mean 80% realization), but that haircut is an assumption.
- **Case sizes are small** relative to a bank like CFG, and CFG is used only as a scale baseline. This does not claim CFG runs these programs.
- **Some conversions are my interpretation:** "2x return" and similar phrases are treated as McKinsey's 3-year ROI multiple.
- **Exhibit 1 timing values** were read from PDF text extraction. Verify against the chart.
- **Unsourced assumptions:** success probability, benefit and build-cost volatility, discount rate, bolt-on build-cost multiplier. These are flagged in `data/assumptions.csv`, and the main ones are stress-tested.

## Structure

```
ai-roi-banking/
├── data/                    all inputs, each with source URL and type
│   ├── mckinsey_cases.csv
│   ├── mckinsey_benchmarks.csv
│   ├── cfg_3q26_baseline.csv
│   └── assumptions.csv
├── src/                     config.py, model.py, charts.py
├── run_analysis.py          entry point
├── results/{charts,tables}  outputs; run_output.txt = console log
├── docs/sources_and_limitations.md
└── requirements.txt
```

## Run

```bash
pip install -r requirements.txt
python run_analysis.py
```

## Sources

- McKinsey, *Global Banking Annual Review 2026: The AI Disruption Dividend*, November 2026
- Citizens Financial Group, *3Q26 earnings press release*, October 16, 2026
