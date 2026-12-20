from pathlib import Path
import pandas as pd

csv_path = Path("data/raw/energydata_complete.csv")
df = pd.read_csv(csv_path)

print("Shape (rows, cols):", df.shape)
print("\nColumns:", list(df.columns))

if "date" in df.columns:
    dt = pd.to_datetime(df["date"], errors="coerce")
    print("\nInvalid dates:", int(dt.isna().sum()))
    print("Date range:", dt.min(), "->", dt.max())
    print("Duplicate timestamps:", int(dt.duplicated().sum()))
    diffs = dt.sort_values().diff().dropna()
    print("Top time intervals:\n", diffs.value_counts().head(5))

print("\nMissing values (>0):")
missing = df.isna().sum()
print(missing[missing > 0] if (missing > 0).any() else "None")

target_cols = [c for c in ["Appliances", "lights"] if c in df.columns]
if target_cols:
    print("\nTarget summary:")
    print(df[target_cols].describe().T[["min", "50%", "mean", "max"]])

out = Path("reports/sanity_summary.txt")
out.write_text(
    f"Rows: {len(df)}, Cols: {df.shape[1]}\n"
    f"Missing total: {int(df.isna().sum().sum())}\n"
    f"Columns: {', '.join(df.columns)}\n",
    encoding="utf-8",
)
print("\nSaved to reports/sanity_summary.txt")
