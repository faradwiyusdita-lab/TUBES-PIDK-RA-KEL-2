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


## Fitur peta interaktif
Website menampilkan peta Provinsi Lampung dengan penanda lokasi 15 kabupaten/kota. Klik penanda untuk melihat luas panen, produksi padi, dan curah hujan sesuai tahun terpilih. Peta dasar menggunakan OpenStreetMap. Batas administratif dicoba dimuat dari layanan geospasial BIG; jika layanan batas tidak tersedia, penanda lokasi tetap ditampilkan. Titik penanda menunjukkan lokasi pusat wilayah secara perkiraan, bukan batas administrasi. Peta membutuhkan koneksi internet.


## Peta tematik (choropleth)
Website menampilkan dua peta berdampingan seperti contoh: peta curah hujan dan peta produksi padi. Setiap kabupaten/kota diberi warna berbeda berdasarkan kelompok relatif rendah, sedang, atau tinggi (pembagian tertil dari nilai pada tahun terpilih). Palet curah hujan menggunakan warna krem–jingga–merah bata, sedangkan produksi padi menggunakan hijau muda–hijau sedang–hijau tua. Klik wilayah untuk melihat nilai tepatnya. Peta berupa poligon vektor tanpa tile raster OpenStreetMap sehingga tidak menggunakan server tile yang sebelumnya menampilkan HTTP 403.

Batas wilayah diambil dari GeoJSON Indonesia-Geojson-2026 (atribut WADMPR dan WADMKK), yang mendokumentasikan sumber geometri BIG dan kode wilayah Kemendagri. Data ini untuk visualisasi; periksa atribusi dan ketentuan sumber sebelum penggunaan lebih lanjut. Sumber: https://github.com/mashadinoor/Indonesia-Geojson-2026

Catatan interpretasi: warna hanya mengelompokkan nilai curah hujan dan produksi padi. Peta ini tidak membuktikan hubungan sebab-akibat antara curah hujan dan hasil pertanian.


Interpretasi: warna menunjukkan kelompok nilai indikator pada masing-masing tahun, bukan bukti bahwa curah hujan menyebabkan perubahan produksi. Hubungan/pengaruh curah hujan terhadap hasil pertanian perlu dianalisis lebih lanjut dengan metode statistik dan data tambahan.


## Pembaruan warna peta
Palet peta tematik diperbarui menjadi warna pastel yang lebih terang: curah hujan menggunakan kuning muda, jingga pastel, dan koral muda; produksi padi menggunakan hijau mint muda hingga hijau mint. Kategori rendah, sedang, dan tinggi tetap dibedakan.
