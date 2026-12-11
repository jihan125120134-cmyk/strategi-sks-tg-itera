# 🎓 Strategi SKS & Analisis Akademik Mahasiswa Teknik Geofisika ITERA

Aplikasi berbasis web interaktif yang dibangun menggunakan **Python** dan **Streamlit** untuk membantu mahasiswa Program Studi **Teknik Geofisika Institut Teknologi Sumatera (ITERA)** dalam menganalisis capaian Indeks Prestasi Kumulatif (IPK), merencanakan strategi pengambilan Satuan Kredit Semester (SKS), serta melakukan simulasi target nilai secara matematis.

---

## ✨ Fitur Utama

1. **Import Otomatis Dokumen SIAKAD ITERA (PDF KHS & CSV):**
   - Mengekstrak data riwayat nilai mata kuliah secara otomatis dari file **PDF KHS** SIAKAD ITERA (mendukung multi-file semester sekaligus) maupun format **CSV**.
2. **Rekomendasi Strategi Otomatis (5 Kemungkinan Optimasi):**
   - Menggunakan algoritma **Linear Programming (`scipy.optimize.linprog`)** untuk menghitung 5 variasi kombinasi distribusi nilai (A, AB, B, BC, C) paling efisien guna mencapai Target IPK pada sisa SKS maupun rencana SKS semester depan.
   - Dilengkapi validasi *Feasibility Check* apabila target IPK melampaui batas maksimal matematis.
3. **Simulasi Mandiri (*What-If Analysis* & Upload PDF KRS):**
   - Mendukung upload **PDF KRS** semester berjalan/depan maupun input mata kuliah rencana secara manual.
   - Tabel interaktif yang memungkinkan pengguna mengubah target nilai tiap mata kuliah dan melihat proyeksi IPS serta IPK akhir secara *real-time*.
4. **Visualisasi Grafik Analisis Akademik:**
   - Menampilkan grafik tren Indeks Prestasi Semester (IPS) terhadap garis target IPK dan diagram distribusi perolehan nilai huruf menggunakan **Matplotlib**.

---

## 🗂️ Struktur Direktori Proyek

```text
strategi-sks-tg-itera/
├── app.py                  # File utama antarmuka web Streamlit & alur simulasi
├── requirements.txt        # Daftar pustaka Python yang dibutuhkan
├── rumus_perhitungan.txt   # Dokumentasi formulasi matematis & model optimasi
├── README.md               # Panduan instalasi dan penggunaan aplikasi
└── modules/
    ├── __init__.py         # Inisialisasi paket modul
    ├── database.py         # Class DatabaseKurikulum (data kurikulum Teknik Geofisika ITERA)
    └── visualizer.py       # Class VisualisasiAkademik (pembuatan grafik Matplotlib)