# Dashboard Pertanian Lampung — Regresi Linear Berganda

Aplikasi Python Flask untuk analisis produksi padi (Y) berdasarkan luas panen (X1) dan curah hujan (X2) menggunakan OLS.

## Menjalankan di komputer
1. Install Python 3.10 atau lebih baru.
2. Ekstrak folder proyek.
3. Buka terminal di folder proyek.
4. Buat virtual environment:
   - Windows: `py -m venv .venv` lalu `.venv\\Scripts\\activate`
   - macOS/Linux: `python3 -m venv .venv` lalu `source .venv/bin/activate`
5. Install paket: `pip install -r requirements.txt`
6. Jalankan: `python app.py`
7. Buka `http://127.0.0.1:5000`.
8. Unggah CSV penelitian melalui tombol Unggah & Analisis.

## Format CSV
Satu baris untuk satu kabupaten/kota pada satu tahun:
`kabupaten_kota,tahun,luas_panen_ha,curah_hujan_mm,produksi_ton`

Contoh header:
`kabupaten_kota,tahun,luas_panen_ha,curah_hujan_mm,produksi_ton`

Gunakan data penelitian asli. File contoh yang dapat diunduh dari dashboard hanya contoh format, bukan data hasil penelitian.

## Metode
- Y: produksi padi (ton)
- X1: luas panen (ha)
- X2: curah hujan (mm)
- Model OLS: Ŷ = β0 + β1(luas_panen/1000) + β2(curah_hujan/100)
- Pembagian data: acak 80:20, seed 42.
- Evaluasi: MAE, MSE, RMSE, R², residual.
- Untuk prediksi lintas waktu, ganti split acak menjadi pemisahan berbasis tahun (latih 2023–2024, uji 2025), jika sesuai tujuan penelitian.

## GitHub
Unggah seluruh isi folder proyek ke repository GitHub. Aplikasi Flask tidak berjalan sebagai situs statis GitHub Pages. Deploy ke layanan yang mendukung Python/Flask (misalnya Render atau Railway), atau jalankan secara lokal. `app.py` adalah backend Python; `templates/index.html` adalah antarmuka web.

## Batasan
Peta poligon kabupaten/kota belum disertakan karena file batas wilayah/GeoJSON dan CSV penelitian asli tidak tersedia pada sesi pembuatan ini. Dashboard menyediakan grafik dan ringkasan per kabupaten/kota; peta dapat ditambahkan setelah GeoJSON Lampung tersedia.
