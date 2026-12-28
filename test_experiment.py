import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient
from scipy.stats import chi2_contingency

from app import app
from pipeline import contrast, holm, power_plan, summarize


def test_against_chi_square():
    x = contrast(1000, 40, 900, 65)
    assert x["p"] == pytest.approx(
        chi2_contingency([[40, 960], [65, 835]], correction=False).pvalue
    )
    assert x["low"] < x["difference"] < x["high"]


def test_null_and_sparse():
    assert contrast(200, 20, 400, 40)["p"] == 1
    with pytest.raises(ValueError):
        contrast(30, 1, 40, 2)


def test_multiple_tests():
    assert np.allclose(holm([0.04, 0.001, 0.03]), [0.06, 0.003, 0.06])


def test_power():
    assert power_plan(0.01, 0.05)["per_arm"] > power_plan(0.01, 0.1)["per_arm"]
    assert 0.8 <= power_plan(0.02)["power"] < 0.801
    with pytest.raises(ValueError):
        power_plan(0.95, 0.2)


def test_bad_flag():
    with pytest.raises(ValueError):
        summarize(
            pd.DataFrame(
                dict(f0=[1], treatment=[3], visit=[1], conversion=[0], exposure=[1])
            )
        )


def test_reconcile():
    d = TestClient(app).get("/report").json()
    assert (
        sum(r["n"] for r in d["segments"]) == sum(a["n"] for a in d["arms"]) == 13979592
    )
    a, b = d["arms"]
    assert d["primary"]["difference"] == pytest.approx(
        b["conversions"] / b["n"] - a["conversions"] / a["n"]
    )
