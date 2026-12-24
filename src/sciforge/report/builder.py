"""
Typst & Markdown Scientific Report Generator for DoE/QbD RSM Analysis.
"""
from __future__ import annotations
import os
import shutil
import subprocess
from typing import List, Optional
from sciforge.doe.design import FactorSpec
from sciforge.doe.analyze import RSMResult


def _df_to_gfm(df) -> str:
    cols = [str(c) for c in df.columns]
    header = "| " + " | ".join(cols) + " |"
    sep = "| " + " | ".join(["---"] * len(cols)) + " |"
    rows = []
    for _, row in df.iterrows():
        cells = []
        for v in row:
            if isinstance(v, float):
                cells.append("N/A" if (v != v) else f"{v:.4f}")
            else:
                cells.append(str(v))
        rows.append("| " + " | ".join(cells) + " |")
    return "\n".join([header, sep] + rows)


def generate_rsm_reports(
    result: RSMResult,
    factors: List[FactorSpec],
    out_dir: str,
    title: str = "QbD Response Surface Optimization Report",
    data_provenance: Optional[str] = None,
) -> dict:
    """Write a Markdown and a Typst report for ``result``.

    ``data_provenance`` states where the response values came from (measurement,
    simulation, literature calibration, synthetic). It is printed directly under
    the title. Pass it whenever the data are not direct measurements; a report
    that does not say where its numbers come from should not leave the machine.
    """
    os.makedirs(out_dir, exist_ok=True)
    opt_str = ", ".join(f"{k} = {v:.3f}" for k, v in result.stationary_point_real.items())

    # 1. Markdown Summary Report
    md_path = os.path.join(out_dir, "analysis_report.md")
    md_lines = [
        f"# {title}",
        "",
    ]
    if data_provenance:
        md_lines += [f"> **Data provenance.** {data_provenance}", ""]
    md_lines += [
        "## 1. Model Fit Summary",
        f"- **Target Response**: `{result.response_name}`",
        f"- **$R^2$**: `{result.r2:.4f}` | **Adjusted $R^2$**: `{result.adj_r2:.4f}` | **Predicted $R^2$**: `{result.pred_r2:.4f}`",
        f"- **RMSE**: `{result.rmse:.4f}` | **Lack-of-Fit p-value**: `{f'{result.lof_pvalue:.4f}' if result.lof_pvalue is not None else 'N/A'}`",
        f"- **Optimal Operating Point**: **{opt_str}** → Predicted `{result.response_name}` = **`{result.predicted_optimum:.4f}`**",
        "",
        "## 2. Parameter Estimates & LogWorth",
        _df_to_gfm(result.coefficients),
        "",
        "## 3. ANOVA Table",
        _df_to_gfm(result.anova),
        "",
    ]
    with open(md_path, "w", encoding="utf-8") as f:
        f.write("\n".join(md_lines))

    # 2. Typst Academic Report
    typ_path = os.path.join(out_dir, "analysis_report.typ")
    coef_rows = []
    for r in result.coefficients.itertuples():
        coef_rows.append(f"  [{r.Term}], [{r.Estimate:.4f}], [{r.StdError:.4f}], [{r.tRatio:.2f}], [{r.pValue:.4f}], [{r.LogWorth:.2f}],")
    coef_table_body = "\n".join(coef_rows)

    prov_typ = (
        f"\n#block(fill: rgb(\"#fff4e5\"), inset: 8pt, radius: 3pt, width: 100%)[\n"
        f"  *Data provenance.* {data_provenance}\n]\n"
        if data_provenance
        else ""
    )

    typ_src = f"""#set page(paper: "a4", margin: (x: 1.8cm, y: 2.0cm))
#set text(font: ("Apple SD Gothic Neo", "Helvetica Neue", "Arial"), size: 10pt)

= {title}
{prov_typ}
== 1. Executive Summary & Optimal Design Space
- *Response Variable*: `{result.response_name}`
- *Goodness-of-Fit*: $R^2 = {result.r2:.4f}$, $R^2_("adj") = {result.adj_r2:.4f}$, $R^2_("pred") = {result.pred_r2:.4f}$, $"RMSE" = {result.rmse:.4f}$
- *Optimal Operating Condition*: *{opt_str}* $\\rightarrow$ Predicted `{result.response_name}` = *{result.predicted_optimum:.4f}*

== 2. Parameter Estimates & Effect Significance (LogWorth)
#table(
  columns: (auto, auto, auto, auto, auto, auto),
  align: (left, right, right, right, right, right),
  [*Term*], [*Estimate*], [*Std. Error*], [*t-Ratio*], [*p-Value*], [*LogWorth*],
{coef_table_body}
)

== 3. Publication Figures (600 DPI)
#grid(
  columns: (1fr, 1fr),
  gutter: 12pt,
  image("fig1_pareto_logworth.png", width: 100%),
  image("fig3_qbd_contour_design_space.png", width: 100%),
)
#v(8pt)
#image("fig2_parity_residuals.png", width: 95%)
"""
    with open(typ_path, "w", encoding="utf-8") as f:
        f.write(typ_src)

    pdf_path: Optional[str] = None
    if shutil.which("typst"):
        candidate_pdf = os.path.join(out_dir, "analysis_report.pdf")
        res = subprocess.run(["typst", "compile", typ_path, candidate_pdf], capture_output=True, text=True)
        if res.returncode == 0 and os.path.exists(candidate_pdf):
            pdf_path = candidate_pdf

    return {"markdown": md_path, "typst": typ_path, "pdf": pdf_path}
