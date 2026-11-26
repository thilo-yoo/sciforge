# SciForge Autonomous Sprint Backlog (`TASKS.md`)

- [x] **T1 (DoE Matrix Core)**: Implement 3-factor Box-Behnken Design (15-run) and Central Composite Design (CCD) with coded/uncoded transformations (`src/sciforge/doe/design.py`).
- [x] **T2 (RSM & ANOVA Solver)**: Implement full quadratic OLS regression, Hat-matrix PRESS / Predicted $R^2$, Pure-Error / Lack-of-Fit F-test, LogWorth ($-\log_{10} p$), and L-BFGS-B constrained Design Space optimizer (`src/sciforge/doe/analyze.py`).
- [x] **T3 (600-DPI Journal Figure Suite)**: Implement ACS / Nature style 4-figure generator (`fig1_pareto`, `fig2_parity_residuals`, `fig3_qbd_contour`, `fig4_3d_surface`) in PNG (600 DPI), Vector PDF, and SVG (`src/sciforge/fig/plots.py`).
- [x] **T4 (Korean HWP v5.0 & HWPX Engine)**: Package binary `olefile+zlib` paragraph replacer (`HWPTAG_PARA_LINE_SEG` stripper) and HWPX XML template engine (`src/sciforge/hwp/patcher.py`).
- [x] **T5 (Autonomous Opportunity Radar)**: Implement zero-LLM SSU:catch scholarship/contest/internship scanner and Markdown report exporter (`src/sciforge/radar/scanner.py`).
- [ ] **T6 (Multi-Response Desirability Function)**: Add Derringer-Suich simultaneous multi-CQA desirability optimization ($D = (d_1 \cdot d_2 \cdots d_m)^{1/m}$) for conflicting bioprocess responses (e.g., minimize `%HMW` while maximizing `Yield` and keeping `Viscosity < 15 cP`).
- [ ] **T7 (Kinetic & Colloid Physics Fitting Module)**: Add non-linear parameter estimation (`scipy.optimize.curve_fit` + bootstrap 95% CI) for DLVO interaction potential, Lumry-Eyring aggregation kinetics, and 1D/2D transient heat transfer.
- [ ] **T8 (Batch Excel-to-HWP/PDF Mail-Merge CLI)**: Add `sciforge hwp-batch template.hwp roster.xlsx -o out_dir/` for B2B certificate/report automation orders.
