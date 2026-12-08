# admin-data-tools

Kumpulan tools kecil buat kerjaan admin & data, dibikin 2x seminggu.

## 1. CSV Cleaner (`csv-cleaner/`)

Bersihin file CSV kotor jadi rapi, tanpa install apa-apa.

```bash
python3 csv-cleaner/clean_csv.py csv-cleaner/sample-data-kotor.csv hasil-bersih.csv
```

Yang dibersihin:
- Header jadi snake_case, spasi di ujung dihapus
- Baris kosong dihapus
- Baris duplikat dihapus
- Spasi berlebih di tiap sel dirapikan

## 2. Data Validator (`data-validator/`)

Cek file CSV data pelanggan sebelum dipakai: email/HP duplikat,
format email & nomor HP salah, kolom wajib kosong, tanggal salah format.

```bash
python3 data-validator/validate.py data-validator/sample-data-kotor.csv
```

Hasilnya: `hasil-valid.csv` (baris valid saja, nomor HP disamakan ke `+62...`)
dan `laporan-error.csv` (baris bermasalah + nomor baris + daftar errornya).
Aturan validasinya bisa diubah di `data-validator/config.py`.
Tes otomatis: `python3 data-validator/test_validator.py`

## 3. Invoice Generator (`invoice-generator/`)

Bikin invoice lengkap buat usaha kecil / freelancer: item banyak,
diskon, PPN 11%, nomor invoice otomatis, ekspor ke HTML (print/PDF)
dan JSON.

```bash
python3 invoice-generator/cli.py invoice-generator/sample-data.json
```

Atau isi lewat tanya jawab di terminal:

```bash
python3 invoice-generator/cli.py --interaktif
```

Hasilnya: ringkasan di terminal + `invoice-<nomor>.html` (buka di
browser buat print / simpan PDF) + `invoice-<nomor>.json`.
Hitungannya: subtotal - diskon, baru PPN 11%, lalu total akhir.
Tes otomatis: `python3 invoice-generator/test_invoice.py` (15 tes)

## 4. Kalkulator Lembur & Gaji (`kalkulator-lembur-gaji/`)

Hitung gaji bulanan karyawan lengkap dengan lembur, tunjangan, dan
potongan — buat admin HRD / usaha kecil yang masih ngitung gaji
pakai kalkulator HP satu-satu.

```bash
python3 kalkulator-lembur-gaji/cli.py kalkulator-lembur-gaji/sample-data.json -o rekap.csv
```

Aturannya ikut Kepmenaker 102/2004: upah/jam = gaji pokok / 173,
lembur hari kerja jam ke-1 dibayar 1,5x lalu 2x, lembur hari libur
2x/3x/4x. Potongan: BPJS Kesehatan 1%, JHT 2%, Jaminan Pensiun 1%,
plus estimasi PPh 21 5% di atas PTKP bulanan Rp4.500.000.
Hasilnya: rincian per karyawan + rekap bulanan + ekspor CSV.
Bisa juga isi satu karyawan lewat tanya jawab: `--interaktif`.
Tes otomatis: `python3 kalkulator-lembur-gaji/test_gaji.py` (18 tes)

Dibuat oleh Muhammad Aditiya Fieri Gunawan.

