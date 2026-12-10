# Data Validator (`data-validator/`)

Halo, saya Aditiya. Tool ini saya bikin buat ngecek file CSV data pelanggan sebelum dipakai: email/HP duplikat,
format email & nomor HP salah, kolom wajib kosong, tanggal salah format.

Tanpa install apa-apa, cuma Python 3 standar.

## Cara pakai

```bash
python3 data-validator/validate.py data-validator/sample-data-kotor.csv
```

Hasilnya:
- `hasil-valid.csv` — baris yang valid saja, sudah dibersihkan
  (spasi berlebih dihapus, nomor HP disamakan ke format `+62...`).
- `laporan-error.csv` — baris bermasalah + nomor baris + daftar errornya.
- Ringkasan di terminal: jumlah valid/bermasalah dan jenis errornya.

Opsi lain:

```bash
python3 data-validator/validate.py data-kamu.csv -o bersih.csv -e error.csv
```

## Yang dicek

| Cek | Aturan |
| --- | --- |
| Kolom wajib | `nama`, `email`, `no_hp` tidak boleh kosong |
| Email | format `nama@domain.tld` |
| Nomor HP | Indonesia: `08xx` / `+62 8xx`, 10–13 digit |
| Tanggal daftar | `YYYY-MM-DD` atau `DD/MM/YYYY` |
| Duplikat | `email` dan `no_hp` tidak boleh sama antar baris |

Aturannya ada di `config.py`, tinggal ubah kalau kolomnya beda.

## Tes

```bash
cd data-validator
python3 test_validator.py
```

Harus keluar `SEMUA TES LULUS`. Tesnya ngecek format email/HP/tanggal
plus hasil validasi `sample-data-kotor.csv` (12 baris: 5 valid, 7 bermasalah).

## File

- `validate.py` — CLI-nya
- `validator.py` — logika inti (bisa dipakai ulang dari script lain)
- `config.py` — aturan validasi
- `test_validator.py` — tes otomatis
- `sample-data-kotor.csv` — contoh data kotor buat nyoba
- `contoh-laporan-error.csv` — contoh laporan error dari data sampel

Dibuat oleh Muhammad Aditiya Fieri Gunawan.
