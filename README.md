# SciForge

Design-of-experiments analysis, publication-size figures, and filling Korean HWP
forms — as a Python package and a command-line tool.

Everything runs locally. There are no API keys, no paid services and no LLM
anywhere in the runtime: the solvers, the F-tests, the plots and the HWP binary
patcher are ordinary deterministic code.

## Output gallery — RSM pipeline on a **synthetic** aggregation (`%HMW`) data set

> **Data provenance — read before citing anything below.**
> The `%HMW` response here is **synthetic**: it is generated inside
> `sciforge.cli.cmd_demo` from a hard-coded quadratic surface plus `N(0, 0.045)`
> noise (`numpy.default_rng(42)`). There is no experiment, no instrument and no
> measured sample behind these numbers. The example exists to exercise the
> DoE → RSM → figure → report path end to end and, because the true coefficients
> are known, to act as a regression check that the solver recovers them.
> It is **not** an experimental finding, and it is **not** the author's
> coursework/Co-op QbD study (different factor ranges, separate analysis in JMP).
> Full statement: [`examples/mab_qbd_demo/DATA_PROVENANCE.md`](examples/mab_qbd_demo/DATA_PROVENANCE.md).

One command (`sciforge demo -o examples/mab_qbd_demo --style acs`) over a 15-run,
3-factor Box-Behnken design in pH (5.2–6.8), NaCl (20–150 mM) and Polysorbate 80
(0.01–0.09 %w/v):

| Effect significance (LogWorth) | Design space contour (pH × NaCl) |
| :---: | :---: |
| ![Pareto LogWorth](docs/assets/fig1_pareto_logworth.png) | ![Design space contour](docs/assets/fig3_qbd_contour_design_space.png) |
| **Parity and residual diagnostics** | **3D response surface** |
| ![Parity and residuals](docs/assets/fig2_parity_residuals.png) | ![3D response surface](docs/assets/fig4_3d_response_surface.png) |

Fit statistics for that run, as the code emits them
(`examples/mab_qbd_demo/fit_stats.json`): `R² = 0.9997`, `Adj R² = 0.9992`,
`Pred R² = 0.9963`, `RMSE = 0.0302`, lack-of-fit `p = 0.3558`.

An R² this high is an artifact of fitting the same quadratic form the data were
drawn from. On real formulation data it would be a reason for suspicion, not a
selling point.

## Modules

| Module | Path | What it does |
| :--- | :--- | :--- |
| `sciforge.doe` | `src/sciforge/doe/` | Box-Behnken and central composite designs with coded/real scaling. Second-order response-surface OLS, hat-matrix leave-one-out PRESS and $R^2_{\text{pred}}$, pure-error / lack-of-fit ANOVA, LogWorth ($-\log_{10} p$), and an L-BFGS-B constrained search for the optimum. |
| `sciforge.fig` | `src/sciforge/fig/` | ACS and Nature style sheets, 600-DPI PNG plus editable Type-42 vector PDF and SVG. Four-panel suite: Pareto LogWorth, parity and residuals, 2D contour with the CQA boundary, 3D surface. |
| `sciforge.hwp` | `src/sciforge/hwp/` | Writes into Korean HWP v5.0 (`olefile` + raw DEFLATE streams) and HWPX (OWPML XML) forms without Hancom Office. Keeps table geometry and character shapes; drops stale line-segmentation caches so the file re-lays out on open. |
| `sciforge.report` | `src/sciforge/report/` | ANOVA tables, parameter estimates and figures into a Markdown or Typst report. Takes a `data_provenance` string and prints it under the title, so a report cannot leave the machine without saying where its numbers came from. |
| `sciforge.radar` | `src/sciforge/radar/` | Keyword scanner for scholarship, datathon, internship and competition notices on the public SSU:catch board. Standard-library `urllib`; run it from cron or launchd. |

## Quick start

```bash
# 1. Install in editable mode
pip install -e ".[dev]"

# 2. Run the 15-run Box-Behnken example on SYNTHETIC data (see DATA_PROVENANCE.md)
#    and generate the 600-DPI figures + Typst report
sciforge demo -o examples/mab_qbd_demo --style acs

# 3. Inspect paragraph records and character shapes inside a Korean .hwp form
sciforge hwp-inspect path/to/official_form.hwp

# 4. Scan the public SSU:catch notice board
sciforge radar -o examples/live_opportunities.md

# 5. Run the tests
pytest -v
```

## Layout

```text
sciforge/
├── CLAUDE.md                   # Coding rules for agent-assisted work on this repo
├── TASKS.md                    # Backlog with T1–T8 acceptance criteria
├── pyproject.toml
├── src/sciforge/
│   ├── cli.py                  # `sciforge` entry point
│   ├── doe/
│   │   ├── design.py           # Box-Behnken and central composite generators
│   │   └── analyze.py          # Quadratic RSM, ANOVA, lack-of-fit, PRESS, optimum
│   ├── fig/plots.py            # 600-DPI raster and vector figures
│   ├── hwp/patcher.py          # HWP v5.0 binary and HWPX XML patcher
│   ├── radar/scanner.py        # SSU:catch notice scanner
│   └── report/builder.py       # Markdown and Typst reports
└── tests/test_sciforge.py
```

## Verification status

Stated plainly so that nothing here is taken for more than it is.

| Area | State | Evidence |
| :--- | :--- | :--- |
| BBD / CCD generation | **Tested** — run counts, coded means, coded levels | `tests/test_sciforge.py::test_t1_bbd_and_ccd_matrix_exactness` |
| Quadratic RSM solver | **Tested** — recovers 10 known coefficients to `atol=1e-3` on noise-free data | `test_t2_exact_quadratic_recovery_and_anova` |
| Demo end-to-end and figure artifacts | **Tested** — all 11 expected files produced, non-trivial size | `test_t4_and_t7_e2e_demo_and_600dpi_figures` |
| HWP v5.0 / HWPX patcher | **Not covered by tests.** Used on specific Korean university forms and checked by opening the result in Hancom Office by hand. Record-level edits can corrupt an unfamiliar form — keep the original and look at the output. | — |
| `radar` scanner | **Not covered by tests.** It parses one site's HTML with a regex and will break whenever that markup changes. | — |
| Typst → PDF | Needs a local `typst` binary; the tests only check that the `.typ` source is written. | — |

Current suite: **3 tests, all passing** (`python -m pytest -q`).

**Reproducibility caveat.** The demo is seeded, so the data and the fit are
reproducible, but the committed `coefficients.csv` / `anova.csv` can differ from a
fresh run in the last few digits (observed: ~1e-13 absolute) because the linear
algebra goes through whichever BLAS the local NumPy is linked against. One
coefficient sits at exactly -0.30175, so that 1e-13 is enough to flip its
4-decimal rendering between `-0.3017` and `-0.3018` in the report tables. Compare
such artifacts with a numeric tolerance, not with `diff`.

## License and reuse

Code in `src/` and `tests/` is MIT — see [`LICENSE`](LICENSE). The example outputs
under `examples/` are synthetic, as described above; reuse them as fixtures, not
as data.

## Author

Thilo Yoo (유병철) — Department of Chemical Engineering, Soongsil University.
[github.com/thilo-yoo](https://github.com/thilo-yoo)
