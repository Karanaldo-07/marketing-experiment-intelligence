# Decision memo · commission a fresh test

**Recommendation** — Use the benchmark to plan an experiment. It cannot support a media purchase. The original effect is obscured by privacy sampling.

## Evidence

Control recorded 80,105 visits and 4,063 conversions among 2,096,937 assigned users. Treatment recorded 576,824 visits and 36,711 conversions among 11,882,655 users. Only 428,212 assigned treatment users were recorded as exposed. Keep assignment as the denominator.

The estimated difference is 11.52 additional conversions per 10,000 assignments (95% interval 10.85 to 12.19), about 59.45% relative to a very low control rate. The approximate two-sided conversion p-value is 7.31 × 10⁻¹⁷⁹. The secondary visit p-value underflows floating point in report.json. Read zero there as below numerical resolution. The three Holm-adjusted segment tests are exploratory and cannot identify a target audience from anonymous features.

## Cost sensitivity

For a hypothetical 100,000 users and $50 margin, $0.02 per assigned user gives about $3,759 estimated net contribution. At $0.08, the same assumptions give about −$2,241. This illustration ignores fixed costs, saturation and uncertainty in margin. It is not observed revenue.

## Before launch

Define eligibility, randomize within campaign, log stable assignments and plan the stopping point. For a 10% relative lift with the benchmark baseline, plan about 848,468 users per equal arm at 80% power and two-sided 5% alpha. Re-estimate using current traffic. Check allocation against the actual design and require a credible lower contribution bound above cost before scaling.
