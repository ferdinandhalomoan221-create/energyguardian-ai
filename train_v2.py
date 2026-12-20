from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, root_mean_squared_error
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

csv_path = Path("data/raw/energydata_complete.csv")
df = pd.read_csv(csv_path)

df["date"] = pd.to_datetime(df["date"], errors="coerce")
df = df.dropna(subset=["date", "Appliances"]).sort_values("date").reset_index(drop=True)

df["hour"] = df["date"].dt.hour
df["day_of_week"] = df["date"].dt.day_of_week
df["is_weekend"] = (df["day_of_week"] >= 5).astype(int)
df["lag_1"] = df["Appliances"].shift(1)
df["lag_6"] = df["Appliances"].shift(6)
df["roll_mean_6"] = df["Appliances"].shift(1).rolling(6).mean()

drop_cols = {"date", "Appliances", "rv1", "rv2"}
feature_cols = [c for c in df.columns if c not in drop_cols]

df_model = df.dropna(subset=feature_cols).reset_index(drop=True)

n = len(df_model)
train_end = int(n * 0.70)
val_end = int(n * 0.85)

train_df = df_model.iloc[:train_end]
val_df = df_model.iloc[train_end:val_end]
test_df = df_model.iloc[val_end:].copy()

X_train, y_train = train_df[feature_cols], train_df["Appliances"]
X_val, y_val = val_df[feature_cols], val_df["Appliances"]
X_test, y_test = test_df[feature_cols], test_df["Appliances"]

ridge = make_pipeline(StandardScaler(), Ridge(alpha=10.0))
ridge.fit(X_train, y_train)

hgb = HistGradientBoostingRegressor(
    max_iter=250,
    learning_rate=0.05,
    max_depth=6,
    random_state=42,
)
hgb.fit(X_train, y_train)

def summarize(name, y_true, y_pred):
    mae = mean_absolute_error(y_true, y_pred)
    rmse = root_mean_squared_error(y_true, y_pred)
    return f"{name}: MAE={mae:.2f}, RMSE={rmse:.2f}"

val_res_hgb = y_val.to_numpy() - hgb.predict(X_val)
threshold = float(np.percentile(np.abs(val_res_hgb), 95))

test_pred_hgb = hgb.predict(X_test)
test_res_hgb = y_test.to_numpy() - test_pred_hgb
test_anom = (np.abs(test_res_hgb) > threshold).astype(int)

# Robustness tests pada X_test
X_missing = X_test.copy()
X_missing.iloc[:12, :4] = np.nan
pred_missing = hgb.predict(X_missing)

X_freeze = X_test.copy()
sensor_cols = [c for c in feature_cols if c.startswith(("T", "RH_"))]
X_freeze.loc[:, sensor_cols] = X_freeze[sensor_cols].iloc[0].values
pred_freeze = hgb.predict(X_freeze)

X_spike = X_test.copy()
X_spike["lag_1"] = X_spike["lag_1"] * 5.0
pred_spike = hgb.predict(X_spike)

artifacts_dir = Path("artifacts")
artifacts_dir.mkdir(exist_ok=True)
joblib.dump(
    {
        "model": hgb,
        "feature_cols": feature_cols,
        "threshold": threshold,
    },
    artifacts_dir / "energy_guardian_hgb.joblib",
)

report_lines = [
    summarize("VAL  - Lag-1", y_val, val_df["lag_1"]),
    summarize("VAL  - Ridge", y_val, ridge.predict(X_val)),
    summarize("VAL  - HGB v2", y_val, hgb.predict(X_val)),
    summarize("TEST - Lag-1", y_test, test_df["lag_1"]),
    summarize("TEST - Ridge", y_test, ridge.predict(X_test)),
    summarize("TEST - HGB v2", y_test, test_pred_hgb),
    f"Threshold (val |residual| p95): {threshold:.2f} Wh",
    f"Test anomalies flagged: {int(test_anom.sum())} / {len(test_anom)}",
    f"Robustness delta MAE (missing_burst): {mean_absolute_error(y_test, pred_missing) - mean_absolute_error(y_test, test_pred_hgb):+.2f}",
    f"Robustness delta MAE (sensor_freeze): {mean_absolute_error(y_test, pred_freeze) - mean_absolute_error(y_test, test_pred_hgb):+.2f}",
    f"Robustness delta MAE (lag_spike_5x): {mean_absolute_error(y_test, pred_spike) - mean_absolute_error(y_test, test_pred_hgb):+.2f}",
]

report_text = "\n".join(report_lines) + "\n"
print(report_text)
Path("reports/model_v2_report.txt").write_text(report_text, encoding="utf-8")

test_out = test_df[["date", "Appliances", "lights"]].copy()
test_out["expected_wh"] = test_pred_hgb
test_out["residual_wh"] = test_res_hgb
test_out["anomaly_flag"] = test_anom
test_out.to_csv("data/processed/test_predictions.csv", index=False)
