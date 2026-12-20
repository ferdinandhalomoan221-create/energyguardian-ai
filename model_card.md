# Model Card — EnergyGuardian AI

- **Tujuan:** Memprediksi pola konsumsi energi wajar gedung dan menandai deviasi (`|residual|`) untuk investigasi efisiensi.
- **Pipeline Training:** Baseline (`src/train_baseline.py`), iterasi lanjutan (`src/train_v2.py`), dan validasi (`src/sanity_check.py`).
- **Metrik Baseline:** [Salin isi/angka dari `reports/baseline_metrics.txt`]
- **Metrik Model v2:** [Salin isi/angka dari `reports/model_v2_report.txt`]
- **Lokasi Artefak / Bobot:** [Isi path artefak lokal atau link model eksternal jika terpisah]
- **Batasan & Risiko:** Akurasi dapat turun pada perubahan regime (renovasi, cuaca ekstrem, sensor drift); bukan pengontrol beban otomatis.
- **Rekomendasi Pemakaian:** Alat bantu keputusan (*decision support*) untuk pengelola gedung, kampus, atau UMKM dengan verifikasi manusia.
