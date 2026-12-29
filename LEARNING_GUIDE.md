# Learning guide · Campaign Conversion Lift and Experiment Design

Start with Python functions, DataFrame indexing, HTTP and basic probability. Review SciPy, two-proportion tests, confidence intervals, power analysis, Holm correction. Keep a copy of the baseline report before experimenting.

## 1. Understand the observation

Diemert, Betlei, Renaudin and Amini, A Large Scale Benchmark for Uplift Modeling, AdKDD 2018. The pinned v2.1 release has 13,979,592 rows, 12 projected inputs and four flags for treatment, conversion, visit and exposure. All parsed cells were finite. All flags were binary, with no conversions outside visits. The release has no stable user identifier to check repeats.

## 2. Trace the code in execution order

- `source.py` checks the SHA-256 digest before replacing a cached snapshot.
- `pipeline.py` builds [report.json](report.json). The report contains counts for each assignment and segment.
- `app.py` serves the report and local Plotly bundle. `index.html` handles interaction and chart updates.
- `test_*.py` contains automated checks. GitHub Actions runs pytest without downloading raw data.

## 3. Work through the reasoning

Stream 120,000 rows at a time and aggregate before testing. Compare assignment groups regardless of exposure. The primary two-sided pooled z-test of equal conversion rates uses independent Bernoulli outcomes and large counts in each cell. The 95% interval uses the unpooled standard error. Report relative lift and Cohen’s h. Visits are descriptive. Apply Holm adjustment to three exploratory tests within anonymous f0 bands. Plan a separate equal-arm study with the arcsine approximation, 5% two-sided alpha and 80% power.

**7. What is the primary null?**

The two assigned groups have equal conversion probability in the working model.

**8. Why avoid comparing exposed users to control?**

Exposure can depend on activity after assignment. Conditioning on it can create selection bias.

**9. Why use all assigned users?**

This keeps the groups defined by initial assignment and avoids filtering on visits.

**10. How do you convert a difference to basis points?**

Multiply the difference in probabilities by 10,000.



## 4. Run your own copy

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

## 5. Exercises

1. Recalculate treatment conversions per 10,000 people using the raw counts.
2. Set cost to $0.08 with $50 margin and check the sign of net contribution.
3. Add an allocation ratio parameter and recalculate standard errors for unequal groups.
4. Design a new fixed-horizon test with known allocation, stable IDs and campaign-level strata. Compare a stratified interval with the pooled estimate.

## Self-check

- [ ] I can sketch Criteo gzip → Chunked checks → Arm counts → Inference → Economics from memory.
- [ ] I can explain the denominator behind this result — Control converted at 0.1938% (4,063/2,096,937), treatment at 0.3089% (36,711/11,882,655). The difference was 11.52 basis points, 95% CI 10.85–12.19. Cohen’s h was 0.0232.
- [ ] I can change one input, predict the direction of the change and test it.
- [ ] I can explain the main caveat in my own words — Criteo pooled several tests and subsampled nonuniformly for privacy. These estimates describe the released benchmark. The original campaign uplift and return cannot be recovered. Independence and allocation cannot be fully audited. Naive intervals ignore clustering and selection.
