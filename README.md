# Singapore Monetary Policy Analysis: S$NEER and CPI Inflation (2010–2025)

An independent econometric study of whether movements in Singapore's
trade-weighted exchange rate (the S$NEER, MAS's main policy tool) are
associated with CPI inflation, using monthly data from 2010 to 2025.

## Key findings
- Year-on-year inflation is extremely persistent; lagged inflation explains most of the variation (R² ≈ 0.96).
- S$NEER terms are jointly significant in the preferred model (Model 5, p = 0.027) but the effect is economically small, and the result depends on the sample window.
- The positive sign is best read as MAS responding to inflation, not exchange-rate pass-through. The regressions cannot test causality.

Full write-up: [Singapore_SNEER_CPI_Report.pdf](Singapore_SNEER_CPI_Report.pdf)

## Data
- CPI: SingStat Table M213752, CPI (2024 = 100), monthly, seasonally adjusted, all items.
- S$NEER: weekly MAS data (835 observations), averaged to monthly.
- Source links: [SingStat Table Builder](https://tablebuilder.singstat.gov.sg), [MAS](https://www.mas.gov.sg)

## Method
Five OLS models of YoY CPI inflation on current and lagged monthly S$NEER changes,
with Newey–West (HAC, 12 lags) standard errors, joint Wald tests, Durbin–Watson and Ljung–Box diagnostics.

## How to run
1. `pip install -r requirements.txt`
2. Keep `analysis.py`, `SNEER.xlsx` and `CPI.xlsx` in the same folder.
3. `python analysis.py`

Outputs: `SNEER_Regression_Results.xlsx`, three research charts, `Residual_ACF.png`.

## Limitations
Residual autocorrelation at 12 months, omitted variables, endogeneity, and short lags
relative to MAS's stated 4–6 quarter transmission horizon. This is exploratory work, not a causal estimate.

*Independent student project by Kaheesha Ahmed.*
