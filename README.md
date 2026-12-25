# admin-data-tools

Halo, saya Aditiya. Repo ini isinya tools kecil buat kerjaan admin sama data, yang saya bikin rutin 2x seminggu. Bukan teori doang, semua bisa langsung jalan.

Saya bikinnya pakai Python standar, nggak usah install apa-apa — kecuali Perapih Excel (no. 5) sama Konverter Data (no. 6, khusus baca/tulis Excel-nya) yang butuh library `openpyxl`.

## 1. CSV Cleaner (`csv-cleaner/`)

Saya bikin ini buat bersihin file CSV yang kotor jadi rapi.

```bash
python3 csv-cleaner/clean_csv.py csv-cleaner/sample-data-kotor.csv hasil-bersih.csv
```

Yang saya bersihin:
- Header jadi snake_case, spasi di ujung dihapus
- Baris kosong dihapus
- Baris duplikat dihapus
- Spasi berlebih di tiap sel dirapikan

## 2. Data Validator (`data-validator/`)

Ini buat ngecek file CSV data pelanggan sebelum dipakai. Saya kesel sendiri kalau data udah dipakai baru ketahuan banyak yang salah, jadi saya bikin alat buat ngecek duluan: email/HP duplikat, format email sama nomor HP salah, kolom wajib kosong, tanggal salah format.

```bash
python3 data-validator/validate.py data-validator/sample-data-kotor.csv
```

Hasilnya: `hasil-valid.csv` (baris valid aja, nomor HP disamain ke `+62...`) sama `laporan-error.csv` (baris bermasalah + nomor baris + daftar errornya).
Aturannya bisa diubah di `data-validator/config.py`.
Tes otomatis: `python3 data-validator/test_validator.py`

## 3. Invoice Generator (`invoice-generator/`)

Saya bikin ini buat bikin invoice lengkap buat usaha kecil / freelancer: item banyak, diskon, PPN 11%, nomor invoice otomatis, terus bisa diekspor ke HTML (print/PDF) sama JSON.

```bash
python3 invoice-generator/cli.py invoice-generator/sample-data.json
```

Atau isi lewat tanya jawab di terminal:

```bash
python3 invoice-generator/cli.py --interaktif
```

Hasilnya: ringkasan di terminal + `invoice-<nomor>.html` (buka di browser buat print / simpan PDF) + `invoice-<nomor>.json`.
Hitungannya: subtotal - diskon, baru PPN 11%, lalu total akhir.
Tes otomatis: `python3 invoice-generator/test_invoice.py` (15 tes)

## 4. Kalkulator Lembur & Gaji (`kalkulator-lembur-gaji/`)

Saya bikin ini buat ngitung gaji bulanan karyawan lengkap sama lembur, tunjangan, dan potongan. Buat admin HRD / usaha kecil yang masih ngitung gaji pakai kalkulator HP satu-satu, ini jauh lebih cepat.

```bash
python3 kalkulator-lembur-gaji/cli.py kalkulator-lembur-gaji/sample-data.json -o rekap.csv
```

Aturannya saya ikutin Kepmenaker 102/2004: upah/jam = gaji pokok / 173, lembur hari kerja jam ke-1 dibayar 1,5x lalu 2x, lembur hari libur 2x/3x/4x. Potongan: BPJS Kesehatan 1%, JHT 2%, Jaminan Pensiun 1%, plus estimasi PPh 21 5% di atas PTKP bulanan Rp4.500.000.
Hasilnya: rincian per karyawan + rekap bulanan + ekspor CSV.
Bisa juga isi satu karyawan lewat tanya jawab: `--interaktif`.
Tes otomatis: `python3 kalkulator-lembur-gaji/test_gaji.py` (18 tes)

## 5. Perapih Excel Multi-Sheet (`perapih-excel/`)

Saya bikin ini buat ngerapihin file Excel yang isinya berantakan, apalagi yang sheet-nya banyak: header jadi `snake_case`, spasi berlebih dirapikan, baris kosong sama duplikat dihapus, tanggal diseragamkan ke `YYYY-MM-DD`, header dibikin tebal + filter + freeze, terus ditambah sheet `Ringkasan` yang isinya jumlah baris sebelum/sesudah per sheet. File lama nggak diubah, hasil selalu file baru.

```bash
pip install openpyxl
python3 perapih-excel/rapikan.py perapih-excel/contoh-data-kotor.xlsx
```

Hasil contoh: Pelanggan 6 baris -> 4 baris, Penjualan 5 baris -> 3 baris, Stok 4 baris -> 3 baris (masing-masing 1 duplikat dihapus, Pelanggan + Penjualan masing-masing 1 baris kosong dihapus).
Tes otomatis: `python3 perapih-excel/test_excel_tidy.py` (9 tes)

## 6. Konverter Data (`konverter-data/`)

Saya bikin ini karena kerjaan admin sering bolak-balik format: data di Excel diminta jadi JSON buat web, atau sebaliknya. Inputnya bisa CSV, JSON, sama Excel (.xlsx); outputnya bisa CSV, JSON, Excel, tabel Markdown, sampai SQL INSERT buat database.

```bash
python3 konverter-data/cli.py convert konverter-data/sample-data.csv hasil.json
python3 konverter-data/cli.py convert konverter-data/sample-data.json hasil.xlsx
python3 konverter-data/cli.py info konverter-data/sample-data.csv
```

Yang saya perhatiin: pemisah CSV titik koma khas Excel Indonesia ditebak otomatis, angka kayak `1.500.000` jadi `1500000` dan `true` jadi boolean (tapi nomor HP `0812...` tetap string, nolnya nggak hilang), JSON bersarang diratakan jadi kolom kayak `kategori.nama`, dan Excel hasilnya headernya tebal + filter + freeze.
Tes otomatis: `python3 konverter-data/test_converter.py` (23 tes)

## 7. Landing Page Jasa Admin & Data (`landing-jasa-admin/`)

Saya bikin halaman buat nawarin jasa admin dan olah data saya sendiri: ada section layanan, penjelasan cara saya ngitung harga, cara kerja, FAQ, sama form order yang estimasi harganya muncul langsung pas diisi. Jadi calon klien nggak perlu nunggu saya balas chat cuma buat tahu kisaran harga.

```bash
cd landing-jasa-admin
python3 -m http.server 8000
# buka http://localhost:8000
```

Harga dihitung terbuka: per 100 baris dengan harga minimum per layanan, diskon volume 5-20% buat 500 baris ke atas, pengali tenggat sampai +80% buat yang kilat. Formnya nggak ngirim data ke server, cuma nyusun pesan order yang bisa disalin ke WhatsApp/email.
Tes otomatis: `node landing-jasa-admin/test_kalkulasi.js` (8 tes)

## 8. Rekap Absensi Karyawan (`rekap-absensi/`)

Saya bikin ini karena rekap absensi manual itu makan waktu: ngecek siapa telat, siapa lembur, siapa izin, satu-satu. Alat ini baca CSV absensi harian, terus jadi rekap per karyawan: hadir/izin/sakit/cuti/alfa, total telat (dengan toleransi 15 menit), pulang cepat, lembur, total jam kerja, sama rata-rata jam masuk.

```bash
python3 rekap-absensi/cli.py rekap-absensi/sample-absensi.csv
```

Baris yang bermasalah saya pisahkan ke laporan error, bukan saya buang diam-diam: duplikat nama+tanggal, jam pulang sebelum jam masuk, tanggal nggak masuk akal, jam kosong padahal hadir. Tanggal boleh `2026-12-01` atau `01/12/2026`, jam boleh `08:05` atau `8.05`.
Tes otomatis: `python3 rekap-absensi/test_absensi.py` (18 tes)

## 9. Rekap Penjualan (`rekap-penjualan/`)

Saya bikin ini buat admin toko / UMKM yang tiap akhir bulan rekap penjualan manual dari CSV: omzet berapa, produk apa yang paling laku, kategori mana yang paling gede. Alat ini baca CSV penjualan, terus hitung total transaksi, qty, omzet setelah diskon, rata-rata per transaksi, rekap per kategori/produk/bulan, sama produk terlaris dari sisi omzet dan qty.

```bash
python3 rekap-penjualan/cli.py rekap-penjualan/sample-penjualan.csv --md laporan.md --csv rekap-kategori.csv
```

Tanggal boleh `2026-12-01` atau `02/12/2026`, angka boleh `85.000` atau `Rp85.000`, pemisah titik koma Excel Indonesia kedeteksi otomatis. Baris bermasalah (tanggal salah, qty 0, produk kosong) saya laporkan pakai nomor barisnya dan nggak ikut dihitung, bukan dibuang diam-diam.
Hasil contoh: 10 transaksi valid, 3 baris bermasalah, omzet Rp2.013.400.
Tes otomatis: `python3 rekap-penjualan/test_penjualan.py` (20 tes)

---

Saya yang bikin semua ini: Muhammad Aditiya Fieri Gunawan.
