# Industrial AI Decision Card — EnergyGuardian AI

1. **Problem:** Deteksi dini pemborosan energi gedung agar audit tidak dilakukan secara acak.
2. **Data:** `data/processed/test_predictions.csv` hasil pipeline data dan validasi `sanity_summary.txt`.
3. **Baseline:** Acuan error awal dari `src/train_baseline.py` (`baseline_metrics.txt`).
4. **Model:** Iterasi `src/train_v2.py` (`model_v2_report.txt`) untuk menekan residual sistematis.
5. **Evidence:** Visualisasi *Expected vs Actual* dan nilai `|residual|` pada dashboard `src/app.py`.
6. **Failure:** *False alarm* akibat lonjakan beban sah, anomali meteran, atau *data drift*.
7. **Action:** Prioritaskan pemeriksaan pada zona/waktu dengan `|residual|` di atas ambang batas.
8. **Guardrail:** Cek ketersediaan file/kolom input, tangani nilai kosong, dan larang pemutusan daya otomatis dari satu prediksi.
9. **Human Review:** Konfirmasi/checklist teknisi atau pengelola sebelum eksekusi tindakan lapangan.
10. **Next Test:** Evaluasi ulang threshold dan latih ulang model saat pola beban bergeser.
