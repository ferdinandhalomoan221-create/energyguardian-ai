from pathlib import Path
import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title="EnergyGuardian AI", layout="wide")
st.title("EnergyGuardian AI — Deteksi Pemborosan Energi Gedung")
st.caption("SDG 7, 12, 13 | Target user: Pengelola gedung, kampus, atau UMKM")

pred_path = Path("data/processed/test_predictions.csv")

if not pred_path.exists():
    st.error("Fallback aktif: data/processed/test_predictions.csv belum ditemukan. Jalankan dulu pipeline data/model.")
    st.stop()

df = pd.read_csv(pred_path)
df["date"] = pd.to_datetime(df["date"], errors="coerce")
df = df.dropna(subset=["date"]).sort_values("date").reset_index(drop=True)

if df.empty:
    st.warning("Fallback aktif: tidak ada baris valid setelah pembersihan timestamp.")
    st.stop()

# Kontrol & simulasi skenario demo
col_ctrl1, col_ctrl2, col_ctrl3 = st.columns(3)
scenario = col_ctrl1.selectbox(
    "Mode / Skenario Uji",
    ["Normal (Test Set)", "Simulasi Spike 5x (Robustness)", "Filter Anomali Saja"],
)
threshold = col_ctrl2.slider("Threshold |residual| (Wh)", min_value=50.0, max_value=300.0, value=131.38, step=5.0)
max_rows = col_ctrl3.slider("Rentang tampilan (baris)", min_value=200, max_value=min(len(df), 2960), value=min(len(df), 1000), step=100)

view_df = df.tail(max_rows).copy()
expected = view_df["expected_wh"].to_numpy()
actual = view_df["Appliances"].to_numpy()

if scenario == "Simulasi Spike 5x (Robustness)":
    actual = actual * 1.8
    st.info("Simulasi lonjakan beban aktif: perhatikan alert meningkat dan wajib verifikasi lapangan.")

residual = actual - expected
view_df["expected_sim_wh"] = expected
view_df["actual_sim_wh"] = actual
view_df["residual_wh"] = residual
view_df["is_anomaly"] = np.abs(residual) > threshold

# Ringkasan KPI
k1, k2, k3, k4 = st.columns(4)
k1.metric("Total Baris Ditampilkan", f"{len(view_df):,}")
k2.metric("Rata-rata Actual (Wh)", f"{np.mean(actual):.1f}")
k3.metric("MAE Tampilan (Wh)", f"{np.mean(np.abs(residual)):.2f}")
k4.metric("Alert Anomali", f"{int(view_df['is_anomaly'].sum()):,}")

# Grafik Expected vs Actual
st.subheader("Expected vs Actual Energy")
chart_df = view_df.set_index("date")[["actual_sim_wh", "expected_sim_wh"]]
st.line_chart(chart_df)

# Daftar jam/area prioritas & rekomendasi aksi
st.subheader("Prioritas Pemeriksaan & Rekomendasi Aksi")
alerts = view_df[view_df["is_anomaly"]].copy()
if scenario == "Filter Anomali Saja":
    alerts = view_df[view_df["is_anomaly"]].copy()

if alerts.empty:
    st.success("Tidak ada anomali melebihi threshold pada rentang ini.")
else:
    alerts["rekomendasi_aksi"] = np.where(
        alerts["residual_wh"] > 0,
        "Cek beban berlebih (HVAC/peralatan/lampu) & pastikan bukan jadwal lembur.",
        "Cek potensi sensor stuck, drop daya, atau meteran terputus.",
    )
    st.dataframe(
        alerts[["date", "actual_sim_wh", "expected_sim_wh", "residual_wh", "rekomendasi_aksi"]].tail(50),
        width="stretch",
    )

# Guardrail & Human-in-the-loop
st.subheader("Guardrail & Human Review")
reviewed = st.checkbox("Saya sudah memverifikasi jadwal operasional/sensor sebelum menindaklanjuti alert ini.")
if reviewed:
    st.success("Status: Siap eskalasi ke teknisi fasilitas (human-in-the-loop tercatat).")
else:
    st.warning("Wajib centang verifikasi manusia sebelum melakukan tindakan mematikan/mengubah beban.")
