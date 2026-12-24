#set page(paper: "a4", margin: (x: 1.8cm, y: 2.0cm))
#set text(font: ("Apple SD Gothic Neo", "Helvetica Neue", "Arial"), size: 10pt)

= QbD Response Surface Optimization on a Synthetic mAb Aggregation (%HMW) Data Set

#block(fill: rgb("#fff4e5"), inset: 8pt, radius: 3pt, width: 100%)[
  *Data provenance.* Synthetic data. The %HMW response is generated inside `sciforge.cli.cmd_demo` from a hard-coded quadratic surface plus N(0, 0.045) noise (numpy seed 42). It is not a laboratory measurement and must not be cited as an experimental result.
]

== 1. Executive Summary & Optimal Design Space
- *Response Variable*: `HMW_pct`
- *Goodness-of-Fit*: $R^2 = 0.9997$, $R^2_("adj") = 0.9992$, $R^2_("pred") = 0.9963$, $"RMSE" = 0.0302$
- *Optimal Operating Condition*: *pH = 5.932, NaCl = 52.091, PS80 = 0.068* $\rightarrow$ Predicted `HMW_pct` = *0.7949*

== 2. Parameter Estimates & Effect Significance (LogWorth)
#table(
  columns: (auto, auto, auto, auto, auto, auto),
  align: (left, right, right, right, right, right),
  [*Term*], [*Estimate*], [*Std. Error*], [*t-Ratio*], [*p-Value*], [*LogWorth*],
  [Intercept], [1.1449], [0.0174], [65.61], [0.0000], [7.81],
  [pH], [0.4446], [0.0107], [41.61], [0.0000], [6.82],
  [NaCl], [0.6284], [0.0107], [58.81], [0.0000], [7.57],
  [PS80], [-0.7485], [0.0107], [-70.05], [0.0000], [7.95],
  [pH*NaCl], [0.5573], [0.0151], [36.88], [0.0000], [6.56],
  [pH*PS80], [-0.0123], [0.0151], [-0.81], [0.4527], [0.34],
  [NaCl*PS80], [-0.3018], [0.0151], [-19.97], [0.0000], [5.24],
  [pH^2], [0.9191], [0.0157], [58.44], [0.0000], [7.56],
  [NaCl^2], [0.4367], [0.0157], [27.76], [0.0000], [5.95],
  [PS80^2], [0.6472], [0.0157], [41.15], [0.0000], [6.80],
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
