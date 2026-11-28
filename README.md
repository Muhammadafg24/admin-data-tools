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

Dibuat oleh Muhammad Aditiya Fieri Gunawan.
