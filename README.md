# Campaign Conversion Lift and Experiment Design

A marketing team needs to know whether a measured conversion difference is precise enough to justify a new campaign test. This lab connects assignment-level analysis with sample planning and break-even costs.

**Control converted at 0.1938% (4,063/2,096,937), treatment at 0.3089% (36,711/11,882,655). The difference was 11.52 basis points, 95% CI 10.85–12.19. Cohen’s h was 0.0232.**

![Running dashboard](dashboard.png)

## What the analysis supports

At an assumed $50 margin, break-even spend is about $0.0576 per assigned user. A 10% relative target needs approximately 848,468 users per arm at the benchmark control rate. Validate costs and a current baseline before any launch.

## Pipeline

```mermaid
flowchart LR
  N0["Criteo gzip"] --> N1["Chunked checks"] --> N2["Arm counts"] --> N3["Inference"] --> N4["Economics"]
```

Stream 120,000 rows at a time and aggregate before testing. Compare assignment groups regardless of exposure. The primary two-sided pooled z-test of equal conversion rates uses independent Bernoulli outcomes and large counts in each cell. The 95% interval uses the unpooled standard error. Report relative lift and Cohen’s h. Visits are descriptive. Apply Holm adjustment to three exploratory tests within anonymous f0 bands. Plan a separate equal-arm study with the arcsine approximation, 5% two-sided alpha and 80% power.

**Stack** — Python 3.12, pandas, NumPy, FastAPI, Plotly, pytest, SciPy, two-proportion tests, confidence intervals, power analysis, Holm correction.

## Data and attribution

[Diemert et al. • Criteo Uplift v2.1 • CC BY-NC-SA 4.0](https://huggingface.co/datasets/criteo/criteo-uplift)

Diemert, Betlei, Renaudin and Amini, A Large Scale Benchmark for Uplift Modeling, AdKDD 2018. The pinned v2.1 release has 13,979,592 rows, 12 projected inputs and four flags for treatment, conversion, visit and exposure. All parsed cells were finite. All flags were binary, with no conversions outside visits. The release has no stable user identifier to check repeats.

[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Attributed noncommercial use only. Share adapted data under the same terms. These terms cover data and applicable derivatives separately from the MIT code license. Tracked data outputs are limited to analytical summaries and, for sales, product-level weekly totals and forecasts. The raw download stays in `.cache`.

## Run locally

From a clean checkout in Windows PowerShell, use Python 3.12 and run these commands in order.

```powershell
uv venv --python 3.12 --seed
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python pipeline.py
.\.venv\Scripts\python -m pytest -q
.\.venv\Scripts\python -m uvicorn app:app --port 8000
```

Install uv first or use `python -m venv .venv` with Python 3.12 instead of line one. On Linux use `python3.12 -m venv .venv` and `.venv/bin/python`. Open [the dashboard](http://127.0.0.1:8000) and [interactive API docs](http://127.0.0.1:8000/docs). Stop with Ctrl+C. The report is included for quick viewing. Run the pipeline before testing all features. Use `python source.py` in the activated environment to refresh the pinned input. Investigate any checksum change before updating it. Restart the server after rebuilding.

Change the audience, contribution margin and cost per assigned user. Segment checks show corrected p-values and three prospective sample sizes. Read [the decision memo](DECISION.md) before interpreting the scenario.

## Validation and scope

Local pytest run — 6 passed with warnings treated as errors. Edge was used to exercise the local interface. Hosted checks run separately. Criteo pooled several tests and subsampled nonuniformly for privacy. These estimates describe the released benchmark. The original campaign uplift and return cannot be recovered. Independence and allocation cannot be fully audited. Naive intervals ignore clustering and selection.

**Next experiment** — Design a new fixed-horizon test with known allocation, stable IDs and campaign-level strata. Compare a stratified interval with the pooled estimate.

## Repository map

- `source.py` checks the SHA-256 digest before replacing a cached snapshot.
- `pipeline.py` builds [report.json](report.json). The report contains counts for each assignment and segment.
- `app.py` serves the report and local Plotly bundle. `index.html` handles interaction and chart updates.
- `test_*.py` contains automated checks. GitHub Actions runs pytest without downloading raw data.

[Learning path](LEARNING_GUIDE.md) · [Interview practice](INTERVIEW_GUIDE.md) · [Résumé notes](RESUME_GUIDE.md)

[Karan Sampat Bise](https://github.com/Karanaldo-07) · [MIT code license](LICENSE)

**Data Analytics Project** · Personal portfolio work. AI tools supported development and documentation.
