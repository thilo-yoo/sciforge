# QbD Response Surface Optimization on a Synthetic mAb Aggregation (%HMW) Data Set

> **Data provenance.** Synthetic data. The %HMW response is generated inside `sciforge.cli.cmd_demo` from a hard-coded quadratic surface plus N(0, 0.045) noise (numpy seed 42). It is not a laboratory measurement and must not be cited as an experimental result.

## 1. Model Fit Summary
- **Target Response**: `HMW_pct`
- **$R^2$**: `0.9997` | **Adjusted $R^2$**: `0.9992` | **Predicted $R^2$**: `0.9963`
- **RMSE**: `0.0302` | **Lack-of-Fit p-value**: `0.3558`
- **Optimal Operating Point**: **pH = 5.932, NaCl = 52.091, PS80 = 0.068** → Predicted `HMW_pct` = **`0.7949`**

## 2. Parameter Estimates & LogWorth
| Term | Estimate | StdError | tRatio | pValue | LogWorth |
| --- | --- | --- | --- | --- | --- |
| Intercept | 1.1449 | 0.0174 | 65.6135 | 0.0000 | 7.8077 |
| pH | 0.4446 | 0.0107 | 41.6130 | 0.0000 | 6.8205 |
| NaCl | 0.6284 | 0.0107 | 58.8070 | 0.0000 | 7.5702 |
| PS80 | -0.7485 | 0.0107 | -70.0514 | 0.0000 | 7.9497 |
| pH*NaCl | 0.5573 | 0.0151 | 36.8761 | 0.0000 | 6.5588 |
| pH*PS80 | -0.0123 | 0.0151 | -0.8140 | 0.4527 | 0.3442 |
| NaCl*PS80 | -0.3018 | 0.0151 | -19.9684 | 0.0000 | 5.2350 |
| pH^2 | 0.9191 | 0.0157 | 58.4387 | 0.0000 | 7.5566 |
| NaCl^2 | 0.4367 | 0.0157 | 27.7650 | 0.0000 | 5.9452 |
| PS80^2 | 0.6472 | 0.0157 | 41.1516 | 0.0000 | 6.7964 |

## 3. ANOVA Table
| Source | DF | SS | MS | F | pValue |
| --- | --- | --- | --- | --- | --- |
| Model | 9 | 15.5777 | 1.7309 | 1894.9246 | 0.0000 |
| Residual | 5 | 0.0046 | 0.0009 | N/A | N/A |
| Lack of Fit | 3 | 0.0034 | 0.0011 | 1.9571 | 0.3558 |
| Pure Error | 2 | 0.0012 | 0.0006 | N/A | N/A |
| Total | 14 | 15.5823 | N/A | N/A | N/A |
