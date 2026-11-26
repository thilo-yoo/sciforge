"""
SciForge Unified Command-Line Interface (`sciforge`).
Subcommands:
- `sciforge demo`: Run full end-to-end bioprocess mAb aggregation QbD Box-Behnken benchmark & generate 600-DPI figures + report
- `sciforge analyze`: Run RSM analysis from CSV + YAML spec
- `sciforge hwp-inspect`: Inspect paragraph indices and character shapes in a Korean .hwp template
- `sciforge radar`: Live-scan SSU:catch for scholarships, datathons, internships, and contests
"""
from __future__ import annotations
import argparse
import json
import os
import sys
import numpy as np
import pandas as pd
import yaml

from sciforge.doe import FactorSpec, generate_bbd, fit_rsm
from sciforge.fig import plot_rsm_suite
from sciforge.report import generate_rsm_reports
from sciforge.hwp import inspect_hwp5_paragraphs
from sciforge.radar import scan_ssu_scatch, export_radar_markdown


def cmd_demo(out_dir: str, style: str = "acs") -> int:
    """
    Generate & analyze the 15-run Box-Behnken bioprocess benchmark:
    High-concentration mAb (150 mg/mL IgG1) aggregation (%HMW) as a function of
    pH (5.2 - 6.8), NaCl Ionic Strength (20 - 150 mM), and Polysorbate 80 (0.01 - 0.09 %w/v).
    """
    os.makedirs(out_dir, exist_ok=True)
    factors = [
        FactorSpec("pH", 5.2, 6.8, ""),
        FactorSpec("NaCl", 20.0, 150.0, "mM"),
        FactorSpec("PS80", 0.01, 0.09, "%w/v"),
    ]
    df = generate_bbd(factors, center_points=3)
    rng = np.random.default_rng(42)

    x1 = df["pH_coded"].to_numpy()
    x2 = df["NaCl_coded"].to_numpy()
    x3 = df["PS80_coded"].to_numpy()

    # Physical mechanistic quadratic surface (Lumry-Eyring + DLVO charge shielding + interfacial saturation)
    hmw = (
        1.12
        + 0.45 * x1
        + 0.62 * x2
        - 0.78 * x3
        + 0.54 * (x1 * x2)   # pH x NaCl electrostatic shielding interaction
        - 0.31 * (x2 * x3)
        + 0.95 * (x1 ** 2)
        + 0.42 * (x2 ** 2)
        + 0.68 * (x3 ** 2)
        + rng.normal(0.0, 0.045, size=len(df))
    )
    df["HMW_pct"] = np.round(hmw, 4)
    csv_path = os.path.join(out_dir, "mab_qbd_bbd_15runs.csv")
    df.to_csv(csv_path, index=False)

    res = fit_rsm(df, factors, response_col="HMW_pct", goal="minimize")
    res.coefficients.to_csv(os.path.join(out_dir, "coefficients.csv"), index=False)
    res.anova.to_csv(os.path.join(out_dir, "anova.csv"), index=False)

    with open(os.path.join(out_dir, "fit_stats.json"), "w", encoding="utf-8") as f:
        json.dump(
            {
                "response": res.response_name,
                "r2": round(res.r2, 6),
                "adj_r2": round(res.adj_r2, 6),
                "pred_r2": round(res.pred_r2, 6),
                "rmse": round(res.rmse, 6),
                "lof_pvalue": round(res.lof_pvalue, 6) if res.lof_pvalue is not None else None,
                "optimum_real": res.stationary_point_real,
                "predicted_optimum": round(res.predicted_optimum, 6),
            },
            f,
            indent=2,
            ensure_ascii=False,
        )

    figs = plot_rsm_suite(res, factors, out_dir=out_dir, style=style, cqa_threshold=1.5)
    rep = generate_rsm_reports(
        res,
        factors,
        out_dir=out_dir,
        title="QbD Response Surface Optimization: High-Concentration mAb Aggregation (%HMW)",
    )
    print(f"[SciForge] Demo completed in: {out_dir}")
    print(f"  R^2 = {res.r2:.4f} | Adj R^2 = {res.adj_r2:.4f} | Pred R^2 = {res.pred_r2:.4f}")
    print(f"  Optimum Recipe: {res.stationary_point_real} -> HMW_pct = {res.predicted_optimum:.4f}%")
    print(f"  Generated {sum(len(v) for v in figs.values())} publication figures & report: {rep['markdown']}")
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="sciforge", description="SciForge Scientific Optimization & Document Engine")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_demo = sub.add_parser("demo", help="Run mAb QbD Box-Behnken 15-run benchmark & generate 600-DPI figures")
    p_demo.add_argument("-o", "--out", default="examples/mab_qbd_demo", help="Output directory")
    p_demo.add_argument("--style", default="acs", choices=["acs", "nature"], help="Journal figure style")

    p_hwp = sub.add_parser("hwp-inspect", help="Inspect paragraphs in an HWP v5.0 file")
    p_hwp.add_argument("hwp_path", help="Path to .hwp file")

    p_radar = sub.add_parser("radar", help="Scan SSU:catch notices for scholarships, contests, and internships")
    p_radar.add_argument("-o", "--out", default="radar_report.md", help="Output Markdown path")

    args = parser.parse_args(argv)
    if args.cmd == "demo":
        return cmd_demo(args.out, args.style)
    elif args.cmd == "hwp-inspect":
        for idx, lvl, cs, txt in inspect_hwp5_paragraphs(args.hwp_path):
            print(f"[{idx:3d}] lvl={lvl} cs={cs}: {txt}")
        return 0
    elif args.cmd == "radar":
        items = scan_ssu_scatch()
        export_radar_markdown(items, args.out)
        print(f"[SciForge Radar] Found {len(items)} matching opportunities -> {args.out}")
        return 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
