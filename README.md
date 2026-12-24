# 🧪 SciForge — Bioprocess QbD/DoE Optimization, 600-DPI Journal Figure Synthesis & Korean HWP Automation

[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-1B4F72?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![DoE / QbD](https://img.shields.io/badge/QbD_%26_RSM-Box--Behnken_%7C_CCD-0284C7?style=for-the-badge)](https://github.com/thilo-yoo/sciforge)
[![Figures](https://img.shields.io/badge/Figures-ACS_%7C_Nature_600_DPI-10B981?style=for-the-badge)](https://github.com/thilo-yoo/sciforge)
[![HWP Engine](https://img.shields.io/badge/Korean_Docs-HWP_v5.0_%26_HWPX-6B4C9A?style=for-the-badge)](https://github.com/thilo-yoo/sciforge)

**SciForge** is a zero-runtime-cost Python engineering suite designed for **chemical & bioprocess engineering research**, **statistical Quality-by-Design (QbD) optimization**, **publication-ready scientific figure synthesis**, and **native Korean HWP/HWPX document automation**.

> **Design Philosophy**: *Zero external LLM runtime dependency.* Every mathematical solver, statistical F-test, 600-DPI vector/raster plot, and binary HWP stream patcher runs deterministically on local hardware or free GitHub Actions runners.

---

## 📊 Output Gallery — RSM pipeline on a **synthetic** mAb aggregation (`%HMW`) data set

> **Data provenance — read before citing anything below.**
> The `%HMW` response in this example is **synthetic**: it is generated inside
> `sciforge.cli.cmd_demo` from a hard-coded quadratic surface plus `N(0, 0.045)`
> noise (`numpy.default_rng(42)`). There is no experiment, no instrument and no
> measured sample behind these numbers. The example exists to exercise the
> DoE → RSM → figure → report path end to end and, because the true coefficients
> are known, to act as a regression check that the solver recovers them.
> It is **not** an experimental finding, and it is **not** the author's
> coursework/Co-op QbD study (different factor ranges, separate analysis in JMP).
> Full statement: [`examples/mab_qbd_demo/DATA_PROVENANCE.md`](examples/mab_qbd_demo/DATA_PROVENANCE.md).

Generated with a single command (`sciforge demo -o examples/mab_qbd_demo --style acs`) on a 15-run, 3-factor **Box-Behnken Design (BBD)** over **pH (5.2–6.8)**, **NaCl ionic strength (20–150 mM)** and **Polysorbate 80 (0.01–0.09 %w/v)**:

| 1. Effect Significance Pareto (`LogWorth`) | 2. Design Space Contour (`pH × NaCl`) |
| :---: | :---: |
| ![Pareto LogWorth](docs/assets/fig1_pareto_logworth.png) | ![QbD Contour](docs/assets/fig3_qbd_contour_design_space.png) |
| **3. Parity & Residual Diagnostics** | **4. 3D Response Surface Mesh** |
| ![Parity & Residuals](docs/assets/fig2_parity_residuals.png) | ![3D Response Surface](docs/assets/fig4_3d_response_surface.png) |

Fit statistics for that run, as emitted by the code (`examples/mab_qbd_demo/fit_stats.json`):
`R² = 0.9997`, `Adj R² = 0.9992`, `Pred R² = 0.9963`, `RMSE = 0.0302`, lack-of-fit `p = 0.3558`.
An R² this high is an artifact of fitting the same quadratic form the data were drawn from;
on real formulation data it would be a reason for suspicion, not a selling point.

---

## 🚀 Core Modules & Capabilities

| Module | Path | Key Engineering Features |
| :--- | :--- | :--- |
| **`sciforge.doe`** | `src/sciforge/doe/` | • Exact **Box-Behnken (BBD)** & **Central Composite (CCD)** matrix generation with coded/real scaling<br>• Full 2nd-order Response Surface OLS, Hat-matrix Leave-One-Out **PRESS / $R^2_{\text{pred}}$**, **Pure-Error / Lack-of-Fit** ANOVA, **LogWorth ($-\log_{10} p$)**, and L-BFGS-B constrained Design Space optimum solver |
| **`sciforge.fig`** | `src/sciforge/fig/` | • **ACS** & **Nature** journal style sheets (`600 DPI` PNG + editable Type-42 font vector PDF & SVG)<br>• Automated 4-panel publication suite: Pareto LogWorth, 1:1 Parity & Residuals, 2D QbD Contour with CQA boundary, 3D Response Surface |
| **`sciforge.hwp`** | `src/sciforge/hwp/` | • Direct binary manipulation of Korean **HWP v5.0 (`olefile` + raw `DEFLATE` stream)** and **HWPX (`OWPML XML`)**<br>• Preserves complex table geometry and character shapes (`HWPTAG_CHAR_SHAPE`) while stripping stale line-segmentation caches (`HWPTAG_PARA_LINE_SEG`) |
| **`sciforge.report`** | `src/sciforge/report/` | • One-click compilation of ANOVA tables, parameter estimates, and 600-DPI figures into **Markdown** and **Typst (`.typ` → `.pdf`)** technical reports |
| **`sciforge.radar`** | `src/sciforge/radar/` | • Autonomous scholarship, datathon, R&D internship, and engineering competition scanner (`SSU:catch` & public feeds) |

---

## ⚡ Quick Start

```bash
# 1. Install in editable mode
pip install -e ".[dev]"

# 2. Run the 15-run Box-Behnken example on SYNTHETIC data (see DATA_PROVENANCE.md)
#    and generate the 600-DPI figures + Typst report
sciforge demo -o examples/mab_qbd_demo --style acs

# 3. Inspect paragraph records & character shapes inside an official Korean .hwp form
sciforge hwp-inspect path/to/official_form.hwp

# 4. Scan the public SSU:catch notice board for scholarships, datathons, internships
sciforge radar -o examples/live_opportunities.md

# 5. Run verification test suite
pytest -v
```

---

## 📂 Repository Architecture

```text
sciforge/
├── CLAUDE.md                   # Autonomous coding & zero-runtime-cost engineering rules
├── TASKS.md                    # Gated development backlog with T1–T8 acceptance criteria
├── pyproject.toml              # Modern PEP 621 package configuration
├── src/sciforge/
│   ├── cli.py                  # Unified CLI entry point (`sciforge`)
│   ├── doe/
│   │   ├── design.py           # Box-Behnken (BBD) & Central Composite (CCD) generators
│   │   └── analyze.py          # Quadratic RSM, ANOVA, Lack-of-Fit, PRESS, L-BFGS-B optimizer
│   ├── fig/
│   │   └── plots.py            # ACS/Nature 600-DPI & vector PDF/SVG figure synthesis
│   ├── hwp/
│   │   └── patcher.py          # HWP v5.0 binary OLE/zlib & HWPX XML patcher
│   ├── radar/
│   │   └── scanner.py          # Keyword scanner for the public SSU:catch notice board
│   └── report/
│       └── builder.py          # Markdown & Typst academic report compiler
└── tests/
    └── test_sciforge.py        # Mathematical & artifact verification test suite
```

---

## ✅ Verification status

Stated plainly so that nothing here is taken for more than it is.

| Area | State | Evidence |
| :--- | :--- | :--- |
| BBD / CCD matrix generation | **Tested** — run counts, coded means, coded levels | `tests/test_sciforge.py::test_t1_bbd_and_ccd_matrix_exactness` |
| Quadratic RSM solver | **Tested** — recovers 10 known coefficients to `atol=1e-3` on noise-free data | `test_t2_exact_quadratic_recovery_and_anova` |
| Demo end-to-end + figure artifacts | **Tested** — all 11 expected files produced, non-trivial size | `test_t4_and_t7_e2e_demo_and_600dpi_figures` |
| HWP v5.0 / HWPX patcher | **Not covered by tests.** Used successfully on specific Korean university forms, verified by opening the result in Hancom Office by hand. Record-level edits can corrupt an unfamiliar form — always keep the original and check the output visually. | — |
| `radar` scanner | **Not covered by tests.** It parses one site's HTML with a regex and will break whenever that markup changes. | — |
| Typst → PDF | Requires a local `typst` binary; the test suite only checks that the `.typ` source is written. | — |

Current suite: **3 tests, all passing** (`python -m pytest -q`).

**Reproducibility caveat.** The demo is seeded, so the data and the fit are
reproducible, but the committed `coefficients.csv` / `anova.csv` can differ from a
fresh run in the last few digits (observed: ~1e-13 absolute) because the linear
algebra goes through whichever BLAS the local NumPy is linked against. One
coefficient sits at exactly -0.30175, so that 1e-13 is enough to flip its
4-decimal rendering between `-0.3017` and `-0.3018` in the report tables. Compare
such artifacts with a numeric tolerance, not with `diff`.

## 📄 License and reuse

Code in `src/` and `tests/` is released under the MIT License — see [`LICENSE`](LICENSE).
The example outputs under `examples/` are synthetic, as described above; reuse them
as fixtures, not as data.

## 👤 Author

**Thilo Yoo (Byeongcheol Yoo)**  
*Department of Chemical Engineering, Soongsil University*  
- **GitHub**: [@thilo-yoo](https://github.com/thilo-yoo) · **IDSX Research Portal**: [thilo-yoo.github.io/idsx-lab](https://thilo-yoo.github.io/idsx-lab/)
