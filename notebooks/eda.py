
import pandas as pd

# Load dataset
df = pd.read_csv("data/telco_churn.csv")

print("\n========== DATASET OVERVIEW ==========")
print("Dataset shape:", df.shape)

print("\n========== DATA TYPES ==========")
print(df.dtypes)

print("\n========== MISSING VALUES ==========")
print(df.isnull().sum())

print("\n========== DUPLICATE RECORDS ==========")
print("Duplicate rows:", df.duplicated().sum())

print("\n========== CHURN DISTRIBUTION ==========")
print(df["Churn"].value_counts())

print("\n========== CHURN PERCENTAGE ==========")
print((df["Churn"].value_counts(normalize=True) * 100).round(2))

print("\n========== NUMERICAL STATISTICS ==========")
print(df.describe())

print("\n========== TOTAL CHARGES CHECK ==========")

df["TotalCharges"] = pd.to_numeric(
    df["TotalCharges"], errors="coerce"
)

print(
    "Invalid or missing TotalCharges:",
    df["TotalCharges"].isnull().sum()
)

print("\n========== EDA COMPLETED ==========")
