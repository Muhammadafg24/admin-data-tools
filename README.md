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

Dibuat oleh Muhammad Aditiya Fieri Gunawan.
