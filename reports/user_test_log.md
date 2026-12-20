# User Test Log — EnergyGuardian AI

| No | Peran User (Anonim) | Skenario Diuji | Threshold / Fitur | Hasil & Feedback | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | Responden 1 (Mahasiswa/Penguji) | Buka URL publik & cek grafik | Tampilan awal (`Normal`) | URL terbuka tanpa instalasi; 1.100 baris, rata-rata 110,5 Wh, MAE 61,22 Wh, grafik tampil | Pass |
| 2 | Responden 2 (Pengelola Gedung) | Geser ambang residual (`\|residual\|`) | Filter anomali (`Spike 5x`) | Alert turun dari 144 (105 Wh) → 96 (175 Wh) → 85 (195 Wh) pada 1.100 baris | Pass |
| 3 | Responden 3 (Staf Fasilitas) | Evaluasi temuan & review | *Human review* (`Spike 5x`) | Banner peringatan lonjakan beban aktif & wajib verifikasi lapangan muncul jelas | Pass |
| 4 | Responden 4 (Dosen/Reviewer) | Cek kejelasan metrik & fallback | Caption & validasi | Perbandingan `Normal` (MAE 61,22) vs `Spike 5x` (MAE 65,49) terbaca; perlu cek logika alert saat spike | Pass |
| 5 | Responden 5 (Akses Mobile) | Cek tata letak di layar kecil | Zero-install web (HP) | KPI 1.100 baris (110,5 Wh, MAE 61,22 Wh, 35 alert) terbaca vertikal; grafik perlu scroll & sudut kanan bawah agak tertutup tombol mengambang | Pass |
