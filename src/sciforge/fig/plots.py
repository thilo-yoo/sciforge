"""
Publication-Grade Scientific Figure Synthesis (600 DPI PNG + Vector PDF/SVG).
Inspired by SciencePlots (ACS, Nature, Elsevier guidelines):
- Single-column width: 3.35 in (ACS) / 3.50 in (Nature)
- Double-column width: 7.00 in
- Inward ticks, high-contrast colorblind-safe Okabe-Ito & Viridis/Plasma palettes,
  editable vector fonts (pdf.fonttype = 42).
"""
from __future__ import annotations
import os
from typing import Dict, List, Optional
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sciforge.doe.design import FactorSpec
from sciforge.doe.analyze import RSMResult, predict_grid


JOURNAL_STYLES: Dict[str, Dict] = {
    "acs": {
        "font.family": "sans-serif",
        "font.sans-serif": ["Arial", "Helvetica", "Apple SD Gothic Neo", "DejaVu Sans"],
        "font.size": 9,
        "axes.labelsize": 9.5,
        "axes.titlesize": 10,
        "axes.linewidth": 0.9,
        "xtick.labelsize": 8.5,
        "ytick.labelsize": 8.5,
        "xtick.direction": "in",
        "ytick.direction": "in",
        "xtick.top": True,
        "ytick.right": True,
        "legend.fontsize": 8,
        "legend.frameon": False,
        "figure.dpi": 300,
        "savefig.dpi": 600,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "svg.fonttype": "none",
    },
    "nature": {
        "font.family": "sans-serif",
        "font.sans-serif": ["Helvetica", "Arial", "Apple SD Gothic Neo", "DejaVu Sans"],
        "font.size": 8.5,
        "axes.labelsize": 9,
        "axes.titlesize": 9.5,
        "axes.linewidth": 0.8,
        "xtick.labelsize": 8,
        "ytick.labelsize": 8,
        "xtick.direction": "out",
        "ytick.direction": "out",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "legend.fontsize": 7.5,
        "legend.frameon": False,
        "figure.dpi": 300,
        "savefig.dpi": 600,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "svg.fonttype": "none",
    },
}


def apply_journal_style(style: str = "acs") -> None:
    plt.rcdefaults()
    cfg = JOURNAL_STYLES.get(style.lower(), JOURNAL_STYLES["acs"])
    plt.rcParams.update(cfg)


def _save_multi(fig: plt.Figure, base_path: str, formats: List[str] = ["png", "pdf", "svg"]) -> List[str]:
    saved = []
    for ext in formats:
        p = f"{base_path}.{ext}"
        fig.savefig(p, dpi=600 if ext == "png" else None, bbox_inches="tight")
        saved.append(p)
    plt.close(fig)
    return saved


def plot_rsm_suite(
    result: RSMResult,
    factors: List[FactorSpec],
    out_dir: str,
    style: str = "acs",
    cqa_threshold: Optional[float] = None,
) -> Dict[str, List[str]]:
    """
    Generate the complete 4-figure publication suite for an RSM analysis:
    1) Pareto Chart of LogWorth (-log10(p)) with p=0.05 significance cutoff
    2) Actual vs. Predicted Parity Plot + Residual Diagnostics
    3) 2D Response Surface Contour & QbD Design Space Map
    4) 3D Response Surface Mesh with Optimum Marker
    """
    os.makedirs(out_dir, exist_ok=True)
    apply_journal_style(style)
    outputs: Dict[str, List[str]] = {}

    # 1. Pareto Chart of LogWorth (excluding Intercept)
    sub = result.coefficients[result.coefficients["Term"] != "Intercept"].copy()
    sub = sub.sort_values("LogWorth", ascending=True)
    fig, ax = plt.subplots(figsize=(4.2, 3.1))
    colors = ["#1B4F72" if lw >= -np.log10(0.05) else "#94A3B8" for lw in sub["LogWorth"]]
    bars = ax.barh(sub["Term"], sub["LogWorth"], color=colors, height=0.65, edgecolor="#0F172A", linewidth=0.5)
    crit = -np.log10(0.05)
    ax.axvline(crit, color="#E11D48", linestyle="--", linewidth=1.1, label="p = 0.05 (LogWorth 1.30)")
    for b, lw in zip(bars, sub["LogWorth"]):
        ax.text(b.get_width() + 0.08, b.get_y() + b.get_height() / 2, f"{lw:.2f}", va="center", fontsize=7.5)
    ax.set_xlabel("LogWorth [$-\\log_{10}(p\\text{-value})$]")
    ax.set_title(f"Effect Significance Pareto — {result.response_name}")
    ax.set_xlim(0, max(sub["LogWorth"].max() * 1.22, 2.0))
    ax.legend(loc="lower right")
    outputs["pareto"] = _save_multi(fig, os.path.join(out_dir, "fig1_pareto_logworth"))

    # 2. Parity & Residual Plot (2-panel double column)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.8, 3.0))
    lims = [min(result.y_true.min(), result.y_pred.min()), max(result.y_true.max(), result.y_pred.max())]
    pad = 0.08 * (lims[1] - lims[0] if lims[1] > lims[0] else 1.0)
    lo, hi = lims[0] - pad, lims[1] + pad
    ax1.plot([lo, hi], [lo, hi], "--", color="#E11D48", linewidth=1.0, label="1:1 Parity")
    ax1.scatter(result.y_true, result.y_pred, c="#0284C7", s=36, edgecolors="#0F172A", linewidth=0.6, zorder=3)
    ax1.set_xlim(lo, hi)
    ax1.set_ylim(lo, hi)
    ax1.set_xlabel(f"Experimental {result.response_name}")
    ax1.set_ylabel(f"Predicted {result.response_name}")
    ax1.set_title(f"Parity ($R^2={result.r2:.4f}$, $R^2_{{adj}}={result.adj_r2:.4f}$)")
    ax1.legend(loc="upper left")

    ax2.axhline(0, color="#64748B", linestyle="--", linewidth=0.9)
    ax2.scatter(result.y_pred, result.residuals, c="#10B981", s=36, edgecolors="#0F172A", linewidth=0.6, zorder=3)
    ax2.set_xlabel(f"Predicted {result.response_name}")
    ax2.set_ylabel("Residuals ($y - \\hat{y}$)")
    ax2.set_title(f"Residual Diagnostics (RMSE = {result.rmse:.4f})")
    fig.tight_layout()
    outputs["parity_residuals"] = _save_multi(fig, os.path.join(out_dir, "fig2_parity_residuals"))

    # 3. 2D Contour & Design Space (Factors 0 vs 1, others at optimum)
    fixed = {idx: float(result.stationary_point_coded[idx]) for idx in range(len(factors))}
    XI, XJ, Z = predict_grid(result, factors, fixed_coded=fixed, axis_i=0, axis_j=1, n_grid=70)
    fig, ax = plt.subplots(figsize=(4.4, 3.5))
    cf = ax.contourf(XI, XJ, Z, levels=18, cmap="YlGnBu_r")
    cs = ax.contour(XI, XJ, Z, levels=8, colors="#0F172A", linewidths=0.55, alpha=0.75)
    ax.clabel(cs, inline=True, fontsize=7, fmt="%.2f")
    if cqa_threshold is not None:
        ax.contour(XI, XJ, Z, levels=[cqa_threshold], colors="#E11D48", linewidths=1.8, linestyles="--")
    opt_x = result.stationary_point_real[factors[0].name]
    opt_y = result.stationary_point_real[factors[1].name]
    ax.scatter([opt_x], [opt_y], marker="*", s=140, c="#F43F5E", edgecolors="#FFFFFF", linewidth=0.8, zorder=5,
               label=f"Optimum ({opt_x:.2f}, {opt_y:.2f}) → {result.predicted_optimum:.2f}")
    cbar = fig.colorbar(cf, ax=ax, pad=0.03)
    cbar.set_label(result.response_name)
    u0 = f" ({factors[0].units})" if factors[0].units else ""
    u1 = f" ({factors[1].units})" if factors[1].units else ""
    ax.set_xlabel(f"{factors[0].name}{u0}")
    ax.set_ylabel(f"{factors[1].name}{u1}")
    ax.set_title(f"QbD Response Surface Contour — {result.response_name}")
    ax.legend(loc="upper right", frameon=True, facecolor="white", framealpha=0.85)
    outputs["contour"] = _save_multi(fig, os.path.join(out_dir, "fig3_qbd_contour_design_space"))

    # 4. 3D Response Surface
    fig = plt.figure(figsize=(5.0, 4.0))
    ax3 = fig.add_subplot(111, projection="3d")
    surf = ax3.plot_surface(XI, XJ, Z, cmap="viridis", edgecolor="none", alpha=0.88, antialiased=True)
    ax3.scatter([opt_x], [opt_y], [result.predicted_optimum], color="#F43F5E", s=70, marker="*", zorder=10)
    ax3.set_xlabel(f"{factors[0].name}{u0}")
    ax3.set_ylabel(f"{factors[1].name}{u1}")
    ax3.set_zlabel(result.response_name)
    ax3.set_title(f"3D Response Surface — {result.response_name}")
    ax3.view_init(elev=26, azim=-128)
    fig.colorbar(surf, ax=ax3, shrink=0.58, aspect=14, pad=0.1)
    outputs["surface3d"] = _save_multi(fig, os.path.join(out_dir, "fig4_3d_response_surface"))

    return outputs
