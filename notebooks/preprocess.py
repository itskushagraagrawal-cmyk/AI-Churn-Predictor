
import pandas as pd

# 1. Load original dataset
df = pd.read_csv("data/telco_churn.csv")

print("Original dataset shape:", df.shape)

# 2. Convert TotalCharges into numeric format
df["TotalCharges"] = pd.to_numeric(
    df["TotalCharges"],
    errors="coerce"
)

# 3. Check missing values after conversion
print("\nMissing values after conversion:")
print(df.isnull().sum())

# 4. Remove rows with missing TotalCharges
df = df.dropna(subset=["TotalCharges"])

# 5. Remove duplicate records if any
df = df.drop_duplicates()

# 6. Save cleaned dataset
df.to_csv("data/telco_churn_clean.csv", index=False)

# 7. Display final results
print("\n========== CLEANING RESULTS ==========")
print("Cleaned dataset shape:", df.shape)
print("Remaining missing values:", df.isnull().sum().sum())
print("Remaining duplicate rows:", df.duplicated().sum())

print("\nCleaned dataset saved successfully!")
