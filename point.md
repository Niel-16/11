# point.md: Catatan Diskusi Final Project DMV 2026

> File ini dibuat agar diskusi bisa dilanjutkan di akun/sesi lain. Tempel isi file ini di awal chat baru.

## 1. Tugas
- Mata kuliah: Data Mining dan Visualisasi, Final Project 2026 (kelompok 2-3 orang).
- Dataset: **Hotel Reservations** (Kaggle, `Hotel Reservations.csv`, 36.275 baris x 19 kolom).
- Luaran: (a) artikel Word gaya Barekeng, (b) dashboard Streamlit/R Shiny ter-deploy, (c) PPT (maks 10 menit), (d) dataset bersih Excel, (e) kode + output, (f) file txt berisi link aplikasi, (g) minimal 30 referensi, 70% jurnal internasional.
- **Deadline: 20 Desember 2026 23.59 via MyITSclassroom.**

## 2. Topik dan Tujuan
- Prediksi pembatalan reservasi hotel (target: `booking_status`, Canceled = 1).
- Tujuan: eksplorasi pola, seleksi fitur, bandingkan 3 model, bangun dashboard.

## 3. Pipeline yang sudah dikerjakan (`analysis.py`)
1. Preprocessing: 0 missing; 37 tanggal tidak valid dibuang -> 36.238 baris; pencilan IQR dipertahankan; fitur baru: arrival_dow, total_nights, total_guests, has_children, price_per_person.
2. EDA: 7 gambar di `figs/`; tingkat batal 32,8%.
3. Seleksi fitur: Mutual Information + importance Random Forest; 22 -> 21 fitur (has_children dibuang).
4. Model: Logistic Regression, Random Forest, XGBoost; split 80/20 stratified, random search 3-fold CV (kriteria F1), random_state 42.
5. Evaluasi: accuracy, precision, recall, F1, ROC-AUC, MCC.

## 4. Hasil kunci (data uji)
| Model | Acc | Prec | Rec | F1 | AUC | MCC |
|---|---|---|---|---|---|---|
| Logistic Regression | 0,806 | 0,739 | 0,632 | 0,681 | 0,863 | 0,547 |
| **Random Forest** | **0,902** | 0,864 | 0,832 | **0,848** | **0,955** | **0,776** |
| XGBoost | 0,890 | 0,857 | 0,798 | 0,827 | 0,952 | 0,747 |

- Fitur terpenting: lead_time, avg_price_per_room, no_of_special_requests, price_per_person, bulan/tanggal kedatangan, segmen Online.
- Lead time median: 122 hari (batal) vs 39 hari (tidak batal). Segmen Online 36,5%, Corporate 10,9%, Complementary 0%. Permintaan khusus 0: 43,2%, 2: 14,6%, >=3: 0%.
- **Sensitivitas duplikat:** 10.275 baris identik selain Booking_ID. Tanpa duplikat fitur (25.965 baris) RF turun ke F1 0,726 dan AUC 0,909. Skor utama = batas atas; harus dijelaskan di artikel/presentasi.
- Efek tahun (2017: 14,8% vs 2018: 36,7%) dan bulan tercampur; belum ada validasi out-of-time.

## 5. Berkas luaran
- `Artikel_Final_Project_DMV.docx` (10 halaman, 36 referensi tersitasi)
- `Presentasi_Final_Project_DMV.pptx` (10 slide + catatan pembicara)
- `Hotel_Reservations_Clean.xlsx`
- `Final_Project_DMV.ipynb` (notebook, sudah berisi output), `kode/analysis.py`, `kode/dedup_check.py`, `output/` (results.json, CSV, gambar)
- `streamlit_app/` (app.py, requirements.txt, model.joblib, hotel_clean.csv, results.json)
- `link_aplikasi.txt` (masih placeholder)

## 6. Yang masih harus dilakukan manusia
- [ ] Isi nama anggota, afiliasi, email di artikel dan PPT.
- [ ] **Deploy** `streamlit_app/` ke Streamlit Community Cloud (repo GitHub; main file `app.py`), lalu isi link di `link_aplikasi.txt`, artikel (Subbab 3.7), dan slide 9. `model.joblib` ~15 MB, aman untuk GitHub.
- [ ] Pindahkan isi artikel ke template resmi Barekeng (belum bisa diunduh dari sesi ini).
- [ ] **Verifikasi semua referensi** (volume, halaman, DOI) sebelum dikumpulkan.
- [x] Notebook `Final_Project_DMV.ipynb` sudah dibuat dan dijalankan (output tersimpan).
- [ ] Latih presentasi, target <= 10 menit.
- [ ] Cek apakah dataset Hotel Reservations tidak dipilih lebih dari 2 kelompok.

## 7. Ide lanjutan
- Validasi out-of-time, SHAP, kalibrasi probabilitas, ruang pencarian hyperparameter lebih luas.


## 8. Update dashboard (INN Insight v3, gaya ungu-pink)
- Dashboard didesain ulang: tema hotel malam (latar siluet hotel SVG, aksen emas/teal/ungu), **tanpa warna merah**.
- 6 halaman: Ringkasan Eksekutif, Eksplorasi (6 tab termasuk kalender kedatangan), Profil Tamu (CI Wilson, segmen berisiko, Sankey), Laboratorium Model (ROC/PR, ambang interaktif, simulasi dampak bisnis), Studio Prediksi (skenario, what-if, skor massal CSV), Tentang.
- Filter global + pintasan (lead >= 90 hari, Online, dll). Fitur dirujuk dari `luxe-hotel-intelligence-v3.zip`.
- File: `streamlit_app/app.py`, `theme.py`, `.streamlit/config.toml`, `requirements.txt` (streamlit>=1.50, streamlit-option-menu).
- Sudah diuji otomatis (AppTest) pada semua halaman; belum di-deploy. Link masih placeholder.
- **v3:** desain ulang mengikuti acuan 'audioatlas' (screenshot dari user): latar ungu, navbar pil melayang (brand `innsight.` + menu + toggle Motion), judul besar dengan kata miring pink ("Kenali *pembatalan.*"), ilustrasi hotel (piringan key fob, key card, bel resepsionis, stiker), kartu KPI berwarna. Sidebar dihapus; filter pindah ke bar di atas halaman. Dependensi `streamlit-option-menu` dihapus.
- Zip `finalproject-DMV-main.zip` dari user = dashboard segmentasi kartu kredit milik tim lain (bukan acuan visual utama).
