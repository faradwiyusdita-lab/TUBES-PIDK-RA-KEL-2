# Dashboard Pertanian Provinsi Lampung

Website interaktif untuk menampilkan data luas panen padi, produksi padi, dan curah hujan menurut kabupaten/kota di Provinsi Lampung untuk tahun 2023, 2024, dan 2025.

## Isi folder
- `index.html` — halaman website (grafik, ringkasan, filter tahun, pencarian tabel).
- `data_pertanian_lampung.csv` — data yang sudah dirapikan dari CSV sumber, dalam format satu baris per kabupaten/kota per tahun.

## Cara menjalankan di komputer
1. Unduh dan ekstrak ZIP.
2. Buka folder `dashboard_pertanian_lampung`.
3. Klik dua kali `index.html` atau buka melalui browser (Chrome/Edge).
4. Pastikan koneksi internet aktif agar pustaka grafik Chart.js dapat dimuat dari CDN.

## Cara memublikasikan website melalui GitHub Pages
1. Masuk ke https://github.com dan login atau buat akun.
2. Klik tombol **New repository**.
3. Isi nama repository, misalnya `dashboard-pertanian-lampung`.
4. Pilih **Public**, lalu klik **Create repository**.
5. Pada halaman repository, klik **Add file → Upload files**.
6. Unggah `index.html` dan `data_pertanian_lampung.csv` (README ini juga boleh diunggah).
7. Klik **Commit changes** untuk menyimpan file.
8. Buka tab **Settings** pada repository.
9. Pilih menu **Pages** di bagian **Code and automation**.
10. Pada bagian **Build and deployment**, pilih **Deploy from a branch**.
11. Pilih branch **main** dan folder **/(root)**, lalu klik **Save**.
12. Tunggu proses publikasi selesai. Alamat website akan tampil di bagian GitHub Pages, biasanya berbentuk:
   `https://USERNAME.github.io/dashboard-pertanian-lampung/`
   Ganti `USERNAME` dengan nama akun GitHub kamu.

## Memperbarui data
Jika ada data baru, perbarui bagian `DATA` di dalam `index.html` atau minta dibuatkan ulang dari CSV terbaru, lalu unggah kembali file yang sudah diperbarui ke repository GitHub.

## Catatan sumber data
File CSV yang diberikan berisi data untuk 15 kabupaten/kota dan tiga tahun (2023–2025). Website menampilkan tiga indikator yang tersedia: luas panen, produksi padi, dan curah hujan. File sumber tidak menyediakan kolom produktivitas terpisah, sehingga indikator tersebut tidak ditampilkan.
