# Marketing experiments and conversion lift

A marketing team needs to know whether a measured conversion difference is precise enough to justify a new campaign test. This lab connects assignment-level analysis with sample planning and break-even costs.

List under personal projects. This is AI-assisted work. Use these bullets after reproducing the results and checking that you can explain the code. No employment or production deployment is implied.

- Streamed 13.98 million benchmark records with bounded-memory validation and funnel checks.
- Estimated a conversion difference of 11.52 basis points with a 95% interval of 10.85–12.19.
- Built an interactive break-even simulator and estimated equal-arm sample sizes for three target effects.

**Skills** — Python 3.12, pandas, NumPy, FastAPI, Plotly, pytest, SciPy, two-proportion tests, confidence intervals, power analysis, Holm correction.

## Evidence

Control converted at 0.1938% (4,063/2,096,937), treatment at 0.3089% (36,711/11,882,655). The difference was 11.52 basis points, 95% CI 10.85–12.19. Cohen’s h was 0.0232. Criteo pooled several tests and subsampled nonuniformly for privacy. These estimates describe the released benchmark. The original campaign uplift and return cannot be recovered. Independence and allocation cannot be fully audited. Naive intervals ignore clustering and selection.

## Tailor the emphasis

- **Data Scientist** — Discuss statistical assumptions and multiple comparisons.
- **Data Analyst** — Trace funnel denominators from raw flags to dashboard.
- **Business Analyst** — Show how margin and cost change the decision.

[GitHub repository](https://github.com/Karanaldo-07/marketing-experiment-intelligence)
