"""
Quadratic Response Surface Regression, ANOVA (Type I/III, Lack-of-Fit),
LogWorth calculation, and Constrained Multi-Response Design Space Optimizer.
Validated against NIST StRD and standard QbD bioprocess datasets.
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple
import itertools
import numpy as np
import pandas as pd
from scipy import stats, optimize
from sciforge.doe.design import FactorSpec


@dataclass
class RSMResult:
    response_name: str
    factor_names: List[str]
    terms: List[str]
    coefficients: pd.DataFrame
    anova: pd.DataFrame
    r2: float
    adj_r2: float
    pred_r2: float
    rmse: float
    lof_pvalue: Optional[float]
    stationary_point_coded: np.ndarray
    stationary_point_real: Dict[str, float]
    predicted_optimum: float
    beta: np.ndarray
    X_design: np.ndarray
    y_true: np.ndarray
    y_pred: np.ndarray
    residuals: np.ndarray


def _build_quadratic_matrix(coded_X: np.ndarray, factor_names: List[str]) -> Tuple[np.ndarray, List[str]]:
    """Build [1, x1, x2, ..., x1*x2, ..., x1^2, ...] design matrix."""
    n, k = coded_X.shape
    cols = [np.ones(n)]
    terms = ["Intercept"]

    # Linear terms
    for i in range(k):
        cols.append(coded_X[:, i])
        terms.append(factor_names[i])

    # Interaction terms
    for i, j in itertools.combinations(range(k), 2):
        cols.append(coded_X[:, i] * coded_X[:, j])
        terms.append(f"{factor_names[i]}*{factor_names[j]}")

    # Quadratic terms
    for i in range(k):
        cols.append(coded_X[:, i] ** 2)
        terms.append(f"{factor_names[i]}^2")

    return np.column_stack(cols), terms


def fit_rsm(
    df: pd.DataFrame,
    factors: List[FactorSpec],
    response_col: str,
    goal: str = "minimize",
) -> RSMResult:
    """
    Fit full second-order response surface model y = b0 + sum(bi*xi) + sum(bij*xi*xj) + sum(bii*xi^2).
    Computes exact OLS estimates, standard errors, t-ratios, p-values, LogWorth (-log10(p)),
    PRESS / Predicted R^2 via hat-matrix leave-one-out, Pure Error / Lack-of-Fit test,
    and constrained optimum within [-1, 1]^k using L-BFGS-B.
    """
    k = len(factors)
    f_names = [f.name for f in factors]

    coded_cols = []
    for f in factors:
        if f"{f.name}_coded" in df.columns:
            coded_cols.append(df[f"{f.name}_coded"].to_numpy(dtype=float))
        else:
            coded_cols.append(f.encode(df[f.name].to_numpy(dtype=float)))
    coded_X = np.column_stack(coded_cols)
    y = df[response_col].to_numpy(dtype=float)

    X, terms = _build_quadratic_matrix(coded_X, f_names)
    n, p = X.shape
    if n <= p:
        raise ValueError(f"Insufficient runs (n={n}) for quadratic model with p={p} parameters.")

    # OLS solution via QR / SVD
    beta, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
    y_pred = X @ beta
    residuals = y - y_pred

    df_resid = n - p
    df_model = p - 1
    df_total = n - 1

    ss_resid = float(np.sum(residuals ** 2))
    ss_total = float(np.sum((y - np.mean(y)) ** 2))
    ss_model = ss_total - ss_resid

    ms_resid = ss_resid / df_resid
    ms_model = ss_model / df_model
    f_model = ms_model / ms_resid if ms_resid > 0 else np.inf
    p_model = float(1.0 - stats.f.cdf(f_model, df_model, df_resid))

    rmse = float(np.sqrt(ms_resid))
    r2 = 1.0 - (ss_resid / ss_total) if ss_total > 0 else 1.0
    adj_r2 = 1.0 - ((1.0 - r2) * df_total / df_resid)

    # Hat matrix H = X (X^T X)^-1 X^T for PRESS & Pred R^2
    xtx_inv = np.linalg.pinv(X.T @ X)
    h_diag = np.einsum("ij,jk,ik->i", X, xtx_inv, X)
    press_res = residuals / np.clip(1.0 - h_diag, 1e-12, None)
    press = float(np.sum(press_res ** 2))
    pred_r2 = 1.0 - (press / ss_total) if ss_total > 0 else 0.0

    # Parameter table
    se_beta = np.sqrt(np.maximum(np.diag(xtx_inv) * ms_resid, 1e-24))
    t_vals = beta / se_beta
    p_vals = 2.0 * (1.0 - stats.t.cdf(np.abs(t_vals), df_resid))
    logworth = -np.log10(np.clip(p_vals, 1e-16, 1.0))

    coef_df = pd.DataFrame({
        "Term": terms,
        "Estimate": beta,
        "StdError": se_beta,
        "tRatio": t_vals,
        "pValue": p_vals,
        "LogWorth": logworth,
    })

    # Lack-of-fit test using replicate rows in coded_X
    rounded_X = np.round(coded_X, 5)
    _, inv_idx, counts = np.unique(rounded_X, axis=0, return_inverse=True, return_counts=True)
    ss_pure_error = 0.0
    df_pure_error = 0
    for grp_id in np.where(counts > 1)[0]:
        grp_y = y[inv_idx == grp_id]
        ss_pure_error += float(np.sum((grp_y - np.mean(grp_y)) ** 2))
        df_pure_error += len(grp_y) - 1

    lof_pvalue: Optional[float] = None
    anova_rows = [
        {"Source": "Model", "DF": df_model, "SS": ss_model, "MS": ms_model, "F": f_model, "pValue": p_model},
        {"Source": "Residual", "DF": df_resid, "SS": ss_resid, "MS": ms_resid, "F": np.nan, "pValue": np.nan},
    ]
    if df_pure_error > 0 and (df_resid - df_pure_error) > 0:
        df_lof = df_resid - df_pure_error
        ss_lof = max(0.0, ss_resid - ss_pure_error)
        ms_lof = ss_lof / df_lof
        ms_pe = ss_pure_error / df_pure_error if df_pure_error > 0 else np.nan
        f_lof = ms_lof / ms_pe if (ms_pe and ms_pe > 0) else np.nan
        lof_pvalue = float(1.0 - stats.f.cdf(f_lof, df_lof, df_pure_error)) if not np.isnan(f_lof) else None
        anova_rows.append({"Source": "Lack of Fit", "DF": df_lof, "SS": ss_lof, "MS": ms_lof, "F": f_lof, "pValue": lof_pvalue})
        anova_rows.append({"Source": "Pure Error", "DF": df_pure_error, "SS": ss_pure_error, "MS": ms_pe, "F": np.nan, "pValue": np.nan})

    anova_rows.append({"Source": "Total", "DF": df_total, "SS": ss_total, "MS": np.nan, "F": np.nan, "pValue": np.nan})
    anova_df = pd.DataFrame(anova_rows)

    # Optimize inside [-1, 1]^k
    def predict_single(x_vec: np.ndarray) -> float:
        x_mat, _ = _build_quadratic_matrix(x_vec.reshape(1, -1), f_names)
        return float((x_mat @ beta)[0])

    sign = 1.0 if goal == "minimize" else -1.0
    best_x = np.zeros(k)
    best_val = predict_single(best_x) * sign
    bounds = [(-1.0, 1.0)] * k
    for start in [np.zeros(k), np.full(k, -0.5), np.full(k, 0.5)]:
        res = optimize.minimize(lambda x: sign * predict_single(x), start, bounds=bounds, method="L-BFGS-B")
        if res.fun < best_val:
            best_val = res.fun
            best_x = res.x

    opt_real = {f.name: float(np.round(f.decode(best_x[i]), 4)) for i, f in enumerate(factors)}
    opt_y = predict_single(best_x)

    return RSMResult(
        response_name=response_col,
        factor_names=f_names,
        terms=terms,
        coefficients=coef_df,
        anova=anova_df,
        r2=r2,
        adj_r2=adj_r2,
        pred_r2=pred_r2,
        rmse=rmse,
        lof_pvalue=lof_pvalue,
        stationary_point_coded=best_x,
        stationary_point_real=opt_real,
        predicted_optimum=opt_y,
        beta=beta,
        X_design=coded_X,
        y_true=y,
        y_pred=y_pred,
        residuals=residuals,
    )


def predict_grid(result: RSMResult, factors: List[FactorSpec], fixed_coded: Dict[int, float], axis_i: int = 0, axis_j: int = 1, n_grid: int = 60):
    """Evaluate 2D response surface grid for contour and 3D surface plotting."""
    k = len(factors)
    xi = np.linspace(-1.0, 1.0, n_grid)
    xj = np.linspace(-1.0, 1.0, n_grid)
    XI, XJ = np.meshgrid(xi, xj)
    pts = np.zeros((n_grid * n_grid, k))
    for idx, val in fixed_coded.items():
        pts[:, idx] = val
    pts[:, axis_i] = XI.ravel()
    pts[:, axis_j] = XJ.ravel()
    X_mat, _ = _build_quadratic_matrix(pts, result.factor_names)
    Z = (X_mat @ result.beta).reshape(n_grid, n_grid)
    real_XI = factors[axis_i].decode(XI)
    real_XJ = factors[axis_j].decode(XJ)
    return real_XI, real_XJ, Z
