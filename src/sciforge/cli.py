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


DEMO_PROVENANCE_SHORT = (
    "Synthetic data. The %HMW response is generated inside `sciforge.cli.cmd_demo` "
    "from a hard-coded quadratic surface plus N(0, 0.045) noise (numpy seed 42). "
    "It is not a laboratory measurement and must not be cited as an experimental result."
)

DEMO_PROVENANCE_LONG = """# Data provenance - `sciforge demo`

## What this data set is
The response column `HMW_pct` in `mab_qbd_bbd_15runs.csv` is **synthetic**. It is
generated in `src/sciforge/cli.py` (`cmd_demo`) by evaluating a hard-coded
second-order polynomial in the three coded factors and adding Gaussian noise:

    hmw = 1.12 + 0.45*x1 + 0.62*x2 - 0.78*x3
          + 0.54*(x1*x2) - 0.31*(x2*x3)
          + 0.95*x1**2 + 0.42*x2**2 + 0.68*x3**2
          + N(0, 0.045)          # numpy default_rng(42)

The factor settings themselves (the 15-run Box-Behnken matrix) are real in the
sense that `generate_bbd` produces a standard BBD; only the measured response is
invented.

## What it is for
Verifying that the DoE matrix generator, the RSM/ANOVA solver, the figure suite
and the report writer run end to end and return self-consistent numbers. Because
the true coefficients are known, the demo doubles as a regression check: the
fitted estimates should recover them to within the injected noise.

## What it is NOT
- Not a wet-lab result. No protein, no SEC-HPLC, no instrument.
- Not the author's coursework/Co-op QbD study. That project used its own factor
  ranges and its own in-silico calibrated response, analysed in JMP; its numbers
  are not reproduced here and the two must not be conflated.
- Not evidence that any particular pH / NaCl / PS80 setting reduces aggregation.

## Why the fit looks near-perfect
R^2 is ~0.9997 by construction: the data are drawn from exactly the quadratic
model that is then fitted, with small noise. A comparable R^2 on real
formulation data would be surprising and should be treated as suspect.
"""


def cmd_demo(out_dir: str, style: str = "acs") -> int:
    """
    Generate & analyze the 15-run Box-Behnken bioprocess benchmark:
    aggregation (%HMW) of a high-concentration mAb formulation as a function of
    pH (5.2 - 6.8), NaCl ionic strength (20 - 150 mM), and Polysorbate 80 (0.01 - 0.09 %w/v).

    IMPORTANT - the response values are SYNTHETIC. %HMW is computed below from a
    hard-coded quadratic surface plus Gaussian noise (seed 42). No laboratory
    measurement is involved. The demo exists to exercise and verify the DoE/RSM,
    figure and report code paths end to end, not to report an experimental result.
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

    # SYNTHETIC response. The coefficients below are chosen by hand so that the
    # surface is shaped like a plausible aggregation response (monotone in PS80,
    # pH x NaCl electrostatic-shielding interaction, curvature in all three
    # factors). They are NOT fitted to, or derived from, any measured data set.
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

    with open(os.path.join(out_dir, "DATA_PROVENANCE.md"), "w", encoding="utf-8") as f:
        f.write(DEMO_PROVENANCE_LONG)

    figs = plot_rsm_suite(res, factors, out_dir=out_dir, style=style, cqa_threshold=1.5)
    rep = generate_rsm_reports(
        res,
        factors,
        out_dir=out_dir,
        title="QbD Response Surface Optimization on a Synthetic mAb Aggregation (%HMW) Data Set",
        data_provenance=DEMO_PROVENANCE_SHORT,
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
