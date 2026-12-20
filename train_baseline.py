from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, root_mean_squared_error
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

csv_path = Path("data/raw/energydata_complete.csv")
df = pd.read_csv(csv_path)

# 1. Bersihkan timestamp invalid & urutkan berdasarkan waktu
df["date"] = pd.to_datetime(df["date"], errors="coerce")
df = df.dropna(subset=["date", "Appliances"]).sort_values("date").reset_index(drop=True)

# 2. Fitur waktu + sensor/cuaca (hindari rv1, rv2 & leakage)
df["hour"] = df["date"].dt.hour
df["dayofweek"] = df["date"].dt.dayofweek
df["is_weekend"] = (df["dayofweek"] >= 5).astype(int)
df["lag_1"] = df["Appliances"].shift(1)
df["lag_6"] = df["Appliances"].shift(6)      # 1 jam lalu (interval 10 menit)
df["roll_mean_6"] = df["Appliances"].shift(1).rolling(6).mean()

drop_cols = {"date", "Appliances", "rv1", "rv2"}
feature_cols = [c for c in df.columns if c not in drop_cols]

df_model = df.dropna(subset=feature_cols).reset_index(drop=True)

# 3. Time-based split (70% train, 15% val, 15% test)
n = len(df_model)
train_end = int(n * 0.70)
val_end = int(n * 0.85)

train_df = df_model.iloc[:train_end]
val_df = df_model.iloc[train_end:val_end]
test_df = df_model.iloc[val_end:]

X_train, y_train = train_df[feature_cols], train_df["Appliances"]
X_val, y_val = val_df[feature_cols], val_df["Appliances"]
X_test, y_test = test_df[feature_cols], test_df["Appliances"]

# 4. Baseline lag_1 (tanpa training)
lag_pred_val = val_df["lag_1"]
lag_pred_test = test_df["lag_1"]

# 5. Model baseline Ridge Regression
model = make_pipeline(StandardScaler(), Ridge(alpha=10.0))
model.fit(X_train, y_train)
ridge_pred_val = model.predict(X_val)
ridge_pred_test = model.predict(X_test)

def metrics_line(name, y_true, y_pred):
    mae = mean_absolute_error(y_true, y_pred)
    rmse = root_mean_squared_error(y_true, y_pred)
    return f"{name}: MAE={mae:.2f}, RMSE={rmse:.2f}"

# 6. Skor anomali awal dari residual di test set
residual = test_df["Appliances"].to_numpy() - ridge_pred_test
threshold = np.percentile(np.abs(residual), 95)
anomaly_flags = (np.abs(residual) > threshold).astype(int)

summary = "\n".join([
    f"Rows used: {len(df_model)} (train={len(train_df)}, val={len(val_df)}, test={len(test_df)})",
    metrics_line("VAL  - Lag-1", y_val, lag_pred_val),
    metrics_line("VAL  - Ridge", y_val, ridge_pred_val),
    metrics_line("TEST - Lag-1", y_test, lag_pred_test),
    metrics_line("TEST - Ridge", y_test, ridge_pred_test),
    f"Anomaly threshold (|residual| p95): {threshold:.2f} Wh",
    f"Flagged anomalies in test: {int(anomaly_flags.sum())} / {len(anomaly_flags)}",
])

print(summary)
out_path = Path("reports/baseline_metrics.txt")
out_path.write_text(summary + "\n", encoding="utf-8")
print(f"\nSaved to {out_path}")
