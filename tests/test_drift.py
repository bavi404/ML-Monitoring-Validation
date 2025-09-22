import numpy as np
import pandas as pd

from app.validation.drift import ks_test_numeric, chi2_test_categorical, psi


def test_ks_detects_shift():
    ref = pd.Series(np.random.normal(0, 1, size=5000))
    cur = pd.Series(np.random.normal(1.2, 1, size=5000))
    stat, p = ks_test_numeric(ref, cur)
    assert p < 0.05 and stat > 0.05


def test_chi2_detects_category_shift():
    ref = pd.Series(np.random.choice(["A", "B", "C"], p=[0.7, 0.2, 0.1], size=5000))
    cur = pd.Series(np.random.choice(["A", "B", "C"], p=[0.3, 0.5, 0.2], size=5000))
    chi2, p = chi2_test_categorical(ref, cur)
    assert p < 0.05


def test_psi_positive_on_shift():
    ref = pd.Series(np.random.normal(0, 1, size=5000))
    cur = pd.Series(np.random.normal(2, 1, size=5000))
    psi_val = psi(ref, cur, bins=10)
    assert psi_val > 0.1


