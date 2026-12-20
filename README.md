# EnergyGuardian AI

Aplikasi monitoring dan deteksi anomali konsumsi energi gedung/fasilitas berbasis dashboard Streamlit (dataset: UCI Appliances Energy Prediction).

## Cara Akses Produk (Tanpa Terminal)
- Buka link aplikasi yang sudah di-deploy di Streamlit Community Cloud (atau gunakan link demo yang dibagikan saat presentasi).
- Di halaman utama, user bisa memilih mode/skenario uji, mengatur threshold `|residual|`, melihat grafik *Expected vs Actual*, mengecek rekomendasi tindakan, dan mencentang verifikasi *human-in-the-loop*.

## Ringkasan Hasil Uji
- Dataset terpakai: 19.729 baris (`train=13810`, `val=2959`, `test=2960`).
- Baseline TEST: `Lag-1` MAE 26.75 (RMSE 66.85) | `Ridge` MAE 28.56 (RMSE 61.97).
- Eksperimen v2 (`HistGradientBoostingRegressor`): MAE TEST 57.91 (RMSE 77.16) — dicatat sebagai *failure case* / analisis *drift* & ketergantungan fitur *lag*, dengan threshold validasi p95 = 131.38 Wh.

## Guardrail & Batasan
- Sistem memberi sinyal anomali dan rekomendasi awal; tindakan mengubah beban/operasional wajib diverifikasi manusia.
- Akurasi dapat turun pada kondisi *sensor freeze*, *missing burst*, atau lonjakan *lag*.

## Struktur Folder Utama
- `src/app.py`: aplikasi dashboard Streamlit
- `src/sanity_check.py`, `src/train_baseline.py`, `src/train_v2.py`: skrip data & eksperimen model
- `data/processed/test_predictions.csv`: hasil prediksi untuk tampilan dashboard
- `artifacts/`: artefak model tersimpan
- `reports/`: kartu dokumentasi & log eksperimen

## Menjalankan Lokal (Khusus Developer)
```cmd
.venv\Scripts\activate
streamlit run src\app.py

## Cara Akses Produk & Deliverables UAS
- **Live App (Zero-Install):** `https://energyguardian-ai.streamlit.app` *(sesuaikan dengan URL asli Streamlit Cloud)*
- **Notebook Eksperimen / Training:** `src/train_baseline.py`, `src/train_v2.py`, `src/sanity_check.py` *(atau cantumkan link notebook jika ada)*
- **Model / Artefak:** `artifacts/` *(atau link eksternal jika terpisah)*
- **Video Demo (<= 3 menit):** `[ISI LINK YOUTUBE/DRIVE]`
- **Presentasi (<= 5 slide):** `[ISI LINK SLIDE/PDF]`
- **Dokumentasi Kartu & Log:**
  - `reports/dataset_card.md`
  - `reports/model_card.md`
  - `reports/decision_card.md`
  - `reports/sdg_impact_card.md`
  - `reports/user_test_log.md`
  - `reports/ai_usage_log.md`

### Demo User Flow
1. Buka URL aplikasi di browser (tanpa instalasi lokal).
2. Pilih skenario/rentang data dan periksa grafik *Expected vs Actual*.
3. Geser ambang `|residual|` untuk menyaring titik anomali.
4. Lakukan *human review* pada temuan sebelum ditindaklanjuti.



