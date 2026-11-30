import sys

print("Singapore Monetary Policy Analysis")
print("Python version:", sys.version)
print("Python is working successfully!")
import pandas
import numpy
import matplotlib
import statsmodels
import openpyxl

print("All libraries installed successfully!")


import pandas as pd

from pathlib import Path

# Locate the folder containing this Python script
folder = Path(__file__).resolve().parent

# Import the Excel datasets
cpi = pd.read_excel(folder / "CPI.xlsx")
sneer = pd.read_excel(folder / "SNEER.xlsx")

# Display the first five rows
print("SINGAPORE CPI DATA")
print(cpi.head())

print("\nSINGAPORE S$NEER DATA")
print(sneer.head())

# Check the column names
print("\nCPI columns:", cpi.columns.tolist())
print("S$NEER columns:", sneer.columns.tolist())

# Check the number of rows
print("\nCPI rows:", len(cpi))
print("S$NEER rows:", len(sneer))


print("\n===== CPI: FIRST 30 ROWS =====")
print(cpi.head(30).to_string())

print("\n===== CPI: LAST 15 ROWS =====")
print(cpi.tail(15).to_string())

print("\n===== SNEER: FIRST 30 ROWS =====")
print(sneer.head(30).to_string())

print("\n===== SNEER: LAST 15 ROWS =====")
print(sneer.tail(15).to_string())



print("\n===== CPI ROWS 5 TO 35 =====")
print(cpi.iloc[5:36].to_string())



import pandas as pd
from pathlib import Path

folder = Path(__file__).resolve().parent

master = pd.read_excel(
    folder / "SNEER.xlsx",
    sheet_name="Master sheet ",
    nrows=192
)

master.columns = [
    "Date",
    "CPI",
    "SNEER",
    "CPI_Inflation_YoY",
    "SNEER_Change",
    "SNEER_Lag1",
    "SNEER_Lag2"
]

print(master.head(15).to_string(index=False))
print("\nTotal observations:", len(master))
print("\nMissing values:")
print(master.isna().sum())



# STEP 10: FIRST OLS REGRESSION

import statsmodels.api as sm

# Keep observations with complete data
regression_data = master[
    ["CPI_Inflation_YoY", "SNEER_Change"]
].dropna()

# Dependent variable: CPI inflation
y = regression_data["CPI_Inflation_YoY"]

# Independent variable: monthly SNEER change
X = regression_data[["SNEER_Change"]]

# Include the regression intercept
X = sm.add_constant(X)

# Estimate OLS regression
model = sm.OLS(y, X).fit()

# Display regression results
print("\n===== FIRST OLS REGRESSION =====")
print(model.summary())

print("\nR-squared:", model.rsquared)
print("Observations:", int(model.nobs))


# STEP 11: LAGGED REGRESSIONS WITH HAC STANDARD ERRORS

variables = [
    "CPI_Inflation_YoY",
    "SNEER_Change",
    "SNEER_Lag1",
    "SNEER_Lag2"
]

data = master[variables].dropna().copy()

models = {
    "Model 1: Current SNEER": ["SNEER_Change"],
    "Model 2: Lag 1": ["SNEER_Lag1"],
    "Model 3: Current + Lag 1 + Lag 2": [
        "SNEER_Change", "SNEER_Lag1", "SNEER_Lag2"
    ]
}

for name, predictors in models.items():

    y = data["CPI_Inflation_YoY"]
    X = sm.add_constant(data[predictors])

    result = sm.OLS(y, X).fit(
        cov_type="HAC",
        cov_kwds={"maxlags": 12}
    )

    print("\n================================")
    print(name)
    print("================================")
    print(result.summary())
    print("R-squared:", round(result.rsquared, 4))
    print("Observations:", int(result.nobs))


# STEP 12: REGRESSION WITH LAGGED INFLATION

# Convert the date column and sort chronologically
master["Date"] = pd.to_datetime(
    master["Date"].astype(str).str.strip(),
    format="%Y %b"
)
master = master.sort_values("Date").reset_index(drop=True)

# Create one-month lag of CPI inflation
master["Inflation_Lag1"] = master["CPI_Inflation_YoY"].shift(1)

# Select variables
variables = [
    "CPI_Inflation_YoY",
    "Inflation_Lag1",
    "SNEER_Change",
    "SNEER_Lag1",
    "SNEER_Lag2"
]

data_dynamic = master[variables].dropna()

y = data_dynamic["CPI_Inflation_YoY"]

X = sm.add_constant(data_dynamic[
    ["Inflation_Lag1", "SNEER_Change",
     "SNEER_Lag1", "SNEER_Lag2"]
])

dynamic_model = sm.OLS(y, X).fit(
    cov_type="HAC",
    cov_kwds={"maxlags": 12}
)

print("\n===== MODEL 4: DYNAMIC REGRESSION =====")
print(dynamic_model.summary())

print("\nR-squared:", round(dynamic_model.rsquared, 4))
print("Observations:", int(dynamic_model.nobs))



# STEP 13: JOINT SIGNIFICANCE TEST

joint_test = dynamic_model.wald_test(
    "SNEER_Change = 0, SNEER_Lag1 = 0, SNEER_Lag2 = 0",
    scalar=True
)

print("\n===== JOINT SIGNIFICANCE TEST =====")
print(joint_test)

# Formal residual autocorrelation test
from statsmodels.stats.diagnostic import acorr_ljungbox

lb_test = acorr_ljungbox(
    dynamic_model.resid,
    lags=[6, 12],
    return_df=True
)

print("\n===== LJUNG-BOX AUTOCORRELATION TEST =====")
print(lb_test)



# STEP 14: RESIDUAL AUTOCORRELATION CHECK

from statsmodels.graphics.tsaplots import plot_acf
import matplotlib.pyplot as plt

# Plot residual autocorrelation
plot_acf(dynamic_model.resid, lags=24)

plt.title("Residual Autocorrelation - Dynamic CPI Model")
plt.xlabel("Lag (Months)")
plt.ylabel("Autocorrelation")
plt.tight_layout()

# Save the figure to your project folder
plt.savefig(
    folder / "Residual_ACF.png",
    dpi=300
)

plt.show()

print("\nResidual ACF chart saved successfully!")
print("STARTING MODEL 5 NOW")
# STEP 15: MODEL WITH 12-MONTH INFLATION LAG

# Create 12-month lag of inflation
master["Inflation_Lag12"] = master["CPI_Inflation_YoY"].shift(12)

variables = [
    "CPI_Inflation_YoY",
    "Inflation_Lag1",
    "Inflation_Lag12",
    "SNEER_Change",
    "SNEER_Lag1",
    "SNEER_Lag2"
]

data_model5 = master[variables].dropna()

y = data_model5["CPI_Inflation_YoY"]

X = sm.add_constant(data_model5[
    ["Inflation_Lag1", "Inflation_Lag12",
     "SNEER_Change", "SNEER_Lag1", "SNEER_Lag2"]
])

model5 = sm.OLS(y, X).fit(
    cov_type="HAC",
    cov_kwds={"maxlags": 12}
)

print("\n===== MODEL 5: 12-MONTH INFLATION LAG =====")
print(model5.summary())

print("\nR-squared:", round(model5.rsquared, 4))
print("Observations:", int(model5.nobs))

# Test residual autocorrelation
lb_model5 = acorr_ljungbox(
    model5.resid,
    lags=[6, 12],
    return_df=True
)

print("\n===== MODEL 5: LJUNG-BOX TEST =====")
print(lb_model5)

# Test joint significance of SNEER variables
joint_model5 = model5.wald_test(
    "SNEER_Change = 0, SNEER_Lag1 = 0, SNEER_Lag2 = 0",
    scalar=True
)

print("\n===== MODEL 5: SNEER JOINT TEST =====")
print(joint_model5)
print("STEP 15 FINISHED SUCCESSFULLY")


# STEP 16: COMPARE MODELS 4 AND 5 ON THE SAME SAMPLE

# Use exactly the same 168 observations for both models
comparison_data = data_model5.copy()

y_compare = comparison_data["CPI_Inflation_YoY"]

# Model 4: Without the 12-month inflation lag
X4_compare = sm.add_constant(comparison_data[
    ["Inflation_Lag1", "SNEER_Change",
     "SNEER_Lag1", "SNEER_Lag2"]
])

model4_compare = sm.OLS(
    y_compare, X4_compare
).fit(cov_type="HAC", cov_kwds={"maxlags": 12})

# Model 5 is already estimated on these 168 observations

print("\n===== STEP 16: FAIR MODEL COMPARISON =====")

comparison_table = pd.DataFrame({
    "Model": ["Model 4", "Model 5"],
    "Observations": [int(model4_compare.nobs), int(model5.nobs)],
    "R-squared": [model4_compare.rsquared, model5.rsquared],
    "Adjusted R-squared": [
        model4_compare.rsquared_adj,
        model5.rsquared_adj
    ],
    "AIC": [model4_compare.aic, model5.aic],
    "BIC": [model4_compare.bic, model5.bic]
})

print(comparison_table.round(4).to_string(index=False))

print("\n===== MODEL 4: COMMON-SAMPLE LJUNG-BOX =====")
print(acorr_ljungbox(
    model4_compare.resid,
    lags=[6, 12],
    return_df=True
))

print("\n===== MODEL 5: LJUNG-BOX =====")
print(acorr_ljungbox(
    model5.resid,
    lags=[6, 12],
    return_df=True
))

print("\nSTEP 16 COMPLETED SUCCESSFULLY")

# STEP 17: EXPORT REGRESSION RESULTS

# Model 5 coefficient table
results_table = pd.DataFrame({
    "Variable": model5.params.index,
    "Coefficient": model5.params.values,
    "Std_Error_HAC": model5.bse.values,
    "P_Value": model5.pvalues.values,
    "CI_Lower": model5.conf_int().iloc[:, 0].values,
    "CI_Upper": model5.conf_int().iloc[:, 1].values
})

# Save regression outputs in one Excel workbook
output_file = folder / "SNEER_Regression_Results.xlsx"

with pd.ExcelWriter(output_file, engine="openpyxl") as writer:
    comparison_table.to_excel(
        writer, sheet_name="Model Comparison", index=False
    )

    results_table.to_excel(
        writer, sheet_name="Model 5 Coefficients", index=False
    )

    lb_model5.to_excel(
        writer, sheet_name="Model 5 Diagnostics"
    )

print("\nSTEP 17 COMPLETED SUCCESSFULLY")
print("Results saved to:", output_file)


# STEP 18: CREATE RESEARCH CHARTS

import matplotlib.pyplot as plt

# Chart 1: Singapore CPI inflation
plt.figure(figsize=(12, 5))
plt.plot(master["Date"], master["CPI_Inflation_YoY"],
         linewidth=1.8)
plt.axhline(0, color="gray", linestyle="--", linewidth=0.8)
plt.title("Singapore CPI Inflation (2010–2025)")
plt.xlabel("Year")
plt.ylabel("CPI Inflation (% YoY)")
plt.grid(alpha=0.25)
plt.tight_layout()
plt.savefig(folder / "Chart_1_CPI_Inflation.png", dpi=300)
plt.close()

# Chart 2: Monthly S$NEER changes
plt.figure(figsize=(12, 5))
plt.plot(master["Date"], master["SNEER_Change"],
         linewidth=1.5)
plt.axhline(0, color="gray", linestyle="--", linewidth=0.8)
plt.title("Singapore S$NEER Monthly Changes (2010–2025)")
plt.xlabel("Year")
plt.ylabel("Monthly S$NEER Change (%)")
plt.grid(alpha=0.25)
plt.tight_layout()
plt.savefig(folder / "Chart_2_SNEER_Changes.png", dpi=300)
plt.close()

# Chart 3: Inflation and S$NEER changes
fig, ax1 = plt.subplots(figsize=(12, 5))

ax1.plot(master["Date"], master["CPI_Inflation_YoY"],
         label="CPI Inflation (% YoY)", linewidth=1.8)
ax1.set_xlabel("Year")
ax1.set_ylabel("CPI Inflation (% YoY)")

ax2 = ax1.twinx()
ax2.plot(master["Date"], master["SNEER_Change"],
         label="S$NEER Monthly Change (%)",
         color="darkorange", alpha=0.7)
ax2.set_ylabel("S$NEER Monthly Change (%)")

plt.title("Singapore CPI Inflation and S$NEER Changes (2010–2025)")
fig.tight_layout()
plt.savefig(folder / "Chart_3_Inflation_vs_SNEER.png", dpi=300)
plt.close()

print("\nSTEP 18 COMPLETED SUCCESSFULLY")
print("Three research charts saved to:", folder)




# STEP 19: SUPPLEMENTARY CHECKS REPORTED IN THE WRITE-UP

# Model 4 on the same 168 observations as Model 5
joint_m4_common = model4_compare.wald_test(
    "SNEER_Change = 0, SNEER_Lag1 = 0, SNEER_Lag2 = 0",
    scalar=True
)
print("\nModel 4 (common sample) SNEER joint test:")
print(joint_m4_common)   # expect about 8.82, p about 0.032

# Sub-period correlations between inflation and S$NEER change
pre = master[(master["Date"] >= "2011-01-01") & (master["Date"] <= "2019-12-31")]
post = master[master["Date"] >= "2020-01-01"]
print("\nCorrelation 2011-2019:",
      round(pre[["CPI_Inflation_YoY", "SNEER_Change"]].corr().iloc[0, 1], 3))   # about 0.10
print("Correlation 2020-2025:",
      round(post[["CPI_Inflation_YoY", "SNEER_Change"]].corr().iloc[0, 1], 3))  # about 0.47
