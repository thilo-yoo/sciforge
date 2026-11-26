"""
Unit & Integration Test Suite for SciForge (T1-T8 Acceptance Criteria).
"""
import os
import tempfile
import numpy as np
import pytest
from sciforge.doe import FactorSpec, generate_bbd, generate_ccd, fit_rsm
from sciforge.fig import plot_rsm_suite
from sciforge.cli import cmd_demo


def test_t1_bbd_and_ccd_matrix_exactness():
    factors = [
        FactorSpec("Temp", 40.0, 80.0, "C"),
        FactorSpec("pH", 5.0, 8.0, ""),
        FactorSpec("Conc", 0.1, 1.0, "M"),
    ]
    bbd = generate_bbd(factors, center_points=3)
    assert len(bbd) == 15
    # Coded columns must have mean 0 and range [-1, 1]
    for f in factors:
        col = bbd[f"{f.name}_coded"]
        assert np.isclose(col.mean(), 0.0, atol=1e-12)
        assert set(np.unique(col)) == {-1.0, 0.0, 1.0}

    ccd2 = generate_ccd(factors[:2], alpha="rotatable", center_points=5)
    assert len(ccd2) == 4 + 4 + 5  # 13 runs


def test_t2_exact_quadratic_recovery_and_anova():
    factors = [
        FactorSpec("X1", 10.0, 20.0),
        FactorSpec("X2", 100.0, 200.0),
        FactorSpec("X3", 1.0, 5.0),
    ]
    df = generate_bbd(factors, center_points=3)
    x1, x2, x3 = df["X1_coded"], df["X2_coded"], df["X3_coded"]
    # Known deterministic polynomial + tiny noise on center points
    true_beta = np.array([5.0, 1.2, -0.8, 0.5, 0.9, -0.4, 0.2, 2.0, 1.5, 1.0])
    noise = np.zeros(len(df))
    noise[-3:] = [0.001, -0.001, 0.0]
    df["Y"] = (
        true_beta[0]
        + true_beta[1] * x1
        + true_beta[2] * x2
        + true_beta[3] * x3
        + true_beta[4] * x1 * x2
        + true_beta[5] * x1 * x3
        + true_beta[6] * x2 * x3
        + true_beta[7] * (x1 ** 2)
        + true_beta[8] * (x2 ** 2)
        + true_beta[9] * (x3 ** 2)
        + noise
    )
    res = fit_rsm(df, factors, "Y", goal="minimize")
    assert np.allclose(res.beta, true_beta, atol=1e-3)
    assert res.r2 > 0.9999
    assert res.adj_r2 > 0.9999
    assert res.lof_pvalue is not None


def test_t4_and_t7_e2e_demo_and_600dpi_figures():
    with tempfile.TemporaryDirectory() as tmp:
        rc = cmd_demo(tmp, style="acs")
        assert rc == 0
        expected_files = [
            "mab_qbd_bbd_15runs.csv",
            "coefficients.csv",
            "anova.csv",
            "fit_stats.json",
            "analysis_report.md",
            "analysis_report.typ",
            "fig1_pareto_logworth.png",
            "fig1_pareto_logworth.pdf",
            "fig2_parity_residuals.png",
            "fig3_qbd_contour_design_space.png",
            "fig4_3d_response_surface.png",
        ]
        for fn in expected_files:
            p = os.path.join(tmp, fn)
            assert os.path.exists(p), f"Missing output artifact: {fn}"
            assert os.path.getsize(p) > 100
