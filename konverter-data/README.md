# Konverter Data

Saya bikin ini karena kerjaan admin sering banget bolak-balik format. Data pelanggan di Excel diminta jadi JSON buat dimasukin ke web, atau data dari sistem keluarnya JSON tapi atasan mintanya Excel. Daripada convert manual satu-satu, saya bikin alatnya sekalian.

Yang bisa diubah:

- Input: CSV, JSON, Excel (.xlsx)
- Output: CSV, JSON, Excel (.xlsx), tabel Markdown (.md), sama SQL INSERT (.sql)

## Cara pakai

```bash
# CSV -> JSON
python3 konverter-data/cli.py convert konverter-data/sample-data.csv hasil.json

# JSON -> Excel
python3 konverter-data/cli.py convert konverter-data/sample-data.json hasil.xlsx

# CSV -> tabel Markdown (buat ditempel ke laporan / README)
python3 konverter-data/cli.py convert konverter-data/sample-data.csv tabel.md

# CSV -> SQL INSERT (buat dimasukin ke database)
python3 konverter-data/cli.py convert konverter-data/sample-data.csv insert.sql --tabel pelanggan

# Lihat isi file dulu sebelum convert
python3 konverter-data/cli.py info konverter-data/sample-data.csv
```

Buat baca/tulis Excel butuh `openpyxl` (`pip install openpyxl`). CSV, JSON, Markdown, sama SQL jalan pakai Python standar aja.

## Hal-hal yang saya perhatiin

- CSV dari Excel Indonesia biasanya pemisahnya titik koma, bukan koma. Itu saya tebak otomatis, jadi nggak usah diatur manual.
- Angka ditebak tipenya: `1.500.000` jadi `1500000`, `true` jadi boolean, sel kosong jadi `null`. Tapi nomor HP kayak `081234567890` tetap string, nol di depannya nggak bakal hilang. Kalau nggak mau ditebak sama sekali, pakai `--tanpa-tebak-tipe`.
- JSON bersarang diratakan: `{"kategori": {"nama": "Minuman"}}` jadi kolom `kategori.nama`, biar muat di tabel.
- JSON yang dibungkus `{"data": [...]}` juga bisa dibaca.
- Excel hasil convert headernya saya bikin tebal berwarna, ada filter, freeze di baris atas, sama lebar kolom ngikutin isi.
- Kalau baris CSV jumlah kolomnya nggak sama kayak header, saya tolak sambil nunjukin baris ke berapa yang salah, daripada hasilnya diam-diam berantakan.

## Contoh hasil

`sample-data.csv` (4 pelanggan) diubah ke JSON, `total_belanja` langsung jadi angka dan `aktif` jadi boolean:

```json
{"nama": "Budi Santoso", "no_hp": "081234567890", "total_belanja": 1500000, "aktif": true}
```

## Tes

```bash
python3 konverter-data/test_converter.py
```

23 tes, isinya ngecek tebak delimiter, tebak tipe, JSON bersarang, bolak-balik CSV/JSON/Excel, output Markdown/SQL, sampai file rusak yang harus ditolak.
