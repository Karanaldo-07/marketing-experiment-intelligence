"""Bounded-memory experiment aggregation. The unit is the assigned user."""

import json
import logging
import math
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm

from source import CACHE, acquire

BINARY = ["treatment", "conversion", "visit", "exposure"]
BANDS = ["f0 below 20", "f0 from 20 to <24", "f0 at least 24"]


def summarize(d):
    if not np.isfinite(d.to_numpy()).all() or not d[BINARY].isin([0, 1]).all().all():
        raise ValueError("Missing, non-finite or invalid flags")
    # Labels are never used to define the three exploratory groups.
    band = np.searchsorted([20, 24], d.f0, side="right")
    return (
        d.assign(band=band, without_visit=(d.conversion > d.visit).astype(int))
        .groupby(["band", "treatment"])
        .agg(
            n=("f0", "size"),
            conversions=("conversion", "sum"),
            visits=("visit", "sum"),
            exposed=("exposure", "sum"),
            without_visit=("without_visit", "sum"),
        )
    )


def collect():
    parts = []
    for i, chunk in enumerate(
        pd.read_csv(acquire(), compression="gzip", chunksize=120000)
    ):
        if set(chunk) != {*[f"f{x}" for x in range(12)], *BINARY}:
            raise ValueError("Schema drift")
        parts.append(summarize(chunk))
        if i % 10 == 0:
            logging.info("Read %s blocks", i + 1)
    total = pd.concat(parts).groupby(level=[0, 1]).sum().reset_index()
    total.to_csv(CACHE / "counts.csv", index=False)
    return total


def contrast(n0, k0, n1, k1):
    if min(k0, k1, n0 - k0, n1 - k1) < 10:
        raise ValueError("Insufficient cells for normal approximation")
    p0, p1 = k0 / n0, k1 / n1
    diff = p1 - p0
    pooled = (k1 + k0) / (n1 + n0)
    z = diff / math.sqrt(pooled * (1 - pooled) * (1 / n0 + 1 / n1))
    se = math.sqrt(p0 * (1 - p0) / n0 + p1 * (1 - p1) / n1)
    h = 2 * (math.asin(math.sqrt(p1)) - math.asin(math.sqrt(p0)))
    return dict(
        control=p0,
        treatment=p1,
        difference=diff,
        relative=diff / p0,
        h=h,
        p=float(2 * norm.sf(abs(z))),
        low=diff - norm.ppf(0.975) * se,
        high=diff + norm.ppf(0.975) * se,
    )


def holm(pvalues):
    order = np.argsort(pvalues)
    values = np.asarray(pvalues)[order] * np.arange(len(pvalues), 0, -1)
    return np.minimum(1, np.maximum.accumulate(values))[np.argsort(order)].tolist()


def power_plan(baseline, relative=0.1, power=0.8):
    """Two independent equal arms, two-sided 5% test, planning approximation."""
    p1 = baseline * (1 + relative)
    if not 0 < baseline < p1 < 1 or not 0.5 < power < 1:
        raise ValueError("Invalid planning rates")
    h = 2 * (math.asin(math.sqrt(p1)) - math.asin(math.sqrt(baseline)))
    n = math.ceil(2 * ((norm.ppf(0.975) + norm.ppf(power)) / h) ** 2)
    shift = h * math.sqrt(n / 2)
    return dict(
        per_arm=n,
        relative=relative,
        power=norm.sf(norm.ppf(0.975) - shift) + norm.cdf(-norm.ppf(0.975) - shift),
    )


def analyze(df):
    def compare(rows, key="conversions"):
        a, b = rows.set_index("treatment").sort_index().to_dict("records")
        return contrast(a["n"], a[key], b["n"], b[key])

    arms = df.groupby("treatment", as_index=False).sum().drop(columns="band")
    primary = compare(arms)
    secondary = compare(arms, "visits")
    segments = [
        dict(band=BANDS[int(i)], n=int(g.n.sum()), **compare(g))
        for i, g in df.groupby("band")
    ]
    for seg, adj in zip(segments, holm([s["p"] for s in segments])):
        seg["adjusted"] = adj
    return dict(
        arms=arms.to_dict("records"),
        primary=primary,
        visits=secondary,
        segments=segments,
        plans=[power_plan(primary["control"], m) for m in [0.05, 0.1, 0.2]],
    )


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    report = analyze(collect())
    Path("report.json").write_text(json.dumps(report, indent=2))
    print(report["arms"], report["primary"], report["plans"])
