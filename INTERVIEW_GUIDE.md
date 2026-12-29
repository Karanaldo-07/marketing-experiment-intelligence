# Interview guide · Campaign Conversion Lift and Experiment Design

## 30 seconds

A marketing team needs to know whether a measured conversion difference is precise enough to justify a new campaign test. This lab connects assignment-level analysis with sample planning and break-even costs. Control converted at 0.1938% (4,063/2,096,937), treatment at 0.3089% (36,711/11,882,655). The difference was 11.52 basis points, 95% CI 10.85–12.19. Cohen’s h was 0.0232. At an assumed $50 margin, break-even spend is about $0.0576 per assigned user. A 10% relative target needs approximately 848,468 users per arm at the benchmark control rate. Validate costs and a current baseline before any launch.

## Two-minute walkthrough

Measure conversion lift by assignment and stress-test campaign economics. Diemert, Betlei, Renaudin and Amini, A Large Scale Benchmark for Uplift Modeling, AdKDD 2018. The pinned v2.1 release has 13,979,592 rows, 12 projected inputs and four flags for treatment, conversion, visit and exposure. All parsed cells were finite. All flags were binary, with no conversions outside visits. The release has no stable user identifier to check repeats.

Stream 120,000 rows at a time and aggregate before testing. Compare assignment groups regardless of exposure. The primary two-sided pooled z-test of equal conversion rates uses independent Bernoulli outcomes and large counts in each cell. The 95% interval uses the unpooled standard error. Report relative lift and Cohen’s h. Visits are descriptive. Apply Holm adjustment to three exploratory tests within anonymous f0 bands. Plan a separate equal-arm study with the arcsine approximation, 5% two-sided alpha and 80% power.

Control converted at 0.1938% (4,063/2,096,937), treatment at 0.3089% (36,711/11,882,655). The difference was 11.52 basis points, 95% CI 10.85–12.19. Cohen’s h was 0.0232. At an assumed $50 margin, break-even spend is about $0.0576 per assigned user. A 10% relative target needs approximately 848,468 users per arm at the benchmark control rate. Validate costs and a current baseline before any launch. Criteo pooled several tests and subsampled nonuniformly for privacy. These estimates describe the released benchmark. The original campaign uplift and return cannot be recovered. Independence and allocation cannot be fully audited. Naive intervals ignore clustering and selection.

I would open the application and demonstrate the following workflow. Change the audience, contribution margin and cost per assigned user. Segment checks show corrected p-values and three prospective sample sizes. Read [the decision memo](DECISION.md) before interpreting the scenario.

## Trace the implementation

Criteo gzip → Chunked checks → Arm counts → Inference → Economics

- `source.py` checks the SHA-256 digest before replacing a cached snapshot.
- `pipeline.py` builds [report.json](report.json). The report contains counts for each assignment and segment.
- `app.py` serves the report and local Plotly bundle. `index.html` handles interaction and chart updates.
- `test_*.py` contains automated checks. GitHub Actions runs pytest without downloading raw data.

## Questions to answer at the keyboard

**1. What decision does the application support?**

Measure conversion lift by assignment and stress-test campaign economics.

**2. Where does the evidence come from?**

Diemert, Betlei, Renaudin and Amini, A Large Scale Benchmark for Uplift Modeling, AdKDD 2018. The pinned v2.1 release has 13,979,592 rows, 12 projected inputs and four flags for treatment, conversion, visit and exposure. All parsed cells were finite. All flags were binary, with no conversions outside visits. The release has no stable user identifier to check repeats.

**3. How does a raw observation reach the screen?**

Criteo gzip → Chunked checks → Arm counts → Inference → Economics. The UI reads the generated report through /report.

**4. Why use a separate pipeline?**

A dashboard interaction should not trigger a new download or change the benchmark. The saved report gives everyone the same starting point.

**5. How can you detect an upstream change?**

source.check hashes the file, then compares it with the pinned digest. Inspect any mismatch before changing the pin.

**6. Why use FastAPI and Plotly together?**

FastAPI provides a typed HTTP boundary and a local JavaScript bundle. Plotly lets the reader inspect points without rerunning Python.

**7. What is the primary null?**

The two assigned groups have equal conversion probability in the working model.

**8. Why avoid comparing exposed users to control?**

Exposure can depend on activity after assignment. Conditioning on it can create selection bias.

**9. Why use all assigned users?**

This keeps the groups defined by initial assignment and avoids filtering on visits.

**10. How do you convert a difference to basis points?**

Multiply the difference in probabilities by 10,000.

**11. Why pool rates in the test?**

Under the null both groups share one probability. Pooling estimates that common value.

**12. Why use an unpooled interval?**

An interval estimates the actual difference, allowing distinct group variances.

**13. What is Cohen’s h?**

Twice the difference of the arcsines of the square roots of both rates. It standardizes differences in proportions.

**14. What is power?**

The chance a specified test rejects its null at the planning effect under its assumptions.

**15. How does Holm work?**

Sort p-values, multiply by decreasing family sizes, enforce monotonicity, cap at one and restore original order.

**16. Does a smaller segment p-value imply a bigger effect?**

No. Precision changes with sample size. Use an interaction test for a difference of effects.

**17. Why skip a 50/50 allocation check?**

The data combines studies and has been subsampled. An expected equal split is unsupported.

**18. When would a tiny p-value still imply no launch?**

If per-person cost exceeds incremental contribution, a positive effect can still lose money.

**19. What did the measured run show?**

Control converted at 0.1938% (4,063/2,096,937), treatment at 0.3089% (36,711/11,882,655). The difference was 11.52 basis points, 95% CI 10.85–12.19. Cohen’s h was 0.0232.

**20. What would you tell a stakeholder?**

At an assumed $50 margin, break-even spend is about $0.0576 per assigned user. A 10% relative target needs approximately 848,468 users per arm at the benchmark control rate. Validate costs and a current baseline before any launch.

**21. What restricts generalization?**

Criteo pooled several tests and subsampled nonuniformly for privacy. These estimates describe the released benchmark. The original campaign uplift and return cannot be recovered. Independence and allocation cannot be fully audited. Naive intervals ignore clustering and selection.

**22. What alternative would you try?**

Design a new fixed-horizon test with known allocation, stable IDs and campaign-level strata. Compare a stratified interval with the pooled estimate.

**23. How do you verify a change?**

Run pytest, rebuild the report and compare both totals and denominators against the committed result. Recalculate treatment conversions per 10,000 people using the raw counts.

**24. How do you know the demo is using your new result?**

Restart the process, download /report and compare it with report.json. Set cost to $0.08 with $50 margin and check the sign of net contribution.

## Reproduce

From a clean checkout in Windows PowerShell, use Python 3.12 and run these commands in order.

```powershell
uv venv --python 3.12 --seed
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python pipeline.py
.\.venv\Scripts\python -m pytest -q
.\.venv\Scripts\python -m uvicorn app:app --port 8000
```

Install uv first or use `python -m venv .venv` with Python 3.12 instead of line one. On Linux use `python3.12 -m venv .venv` and `.venv/bin/python`. Open [the dashboard](http://127.0.0.1:8000) and [interactive API docs](http://127.0.0.1:8000/docs). Stop with Ctrl+C. The report is included for quick viewing. Run the pipeline before testing all features. Use `python source.py` in the activated environment to refresh the pinned input. Investigate any checksum change before updating it. Restart the server after rebuilding.
