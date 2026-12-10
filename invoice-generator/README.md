# Invoice Generator (`invoice-generator/`)

Halo, saya Aditiya. Tool ini saya bikin buat bikin invoice lengkap buat usaha kecil / freelancer: item banyak,
diskon, PPN 11%, nomor invoice otomatis, lalu ekspor ke HTML yang
bisa di-print (atau simpan jadi PDF) dan JSON.

Tanpa install apa-apa, cuma Python 3 standar.

## Cara pakai

Dari file JSON (contohnya sudah ada di `sample-data.json`):

```bash
python3 invoice-generator/cli.py invoice-generator/sample-data.json
```

Atau isi lewat tanya jawab di terminal:

```bash
python3 invoice-generator/cli.py --interaktif
```

Opsi lain:

```bash
python3 invoice-generator/cli.py data.json --tanpa-ppn -o hasil/
```

Hasilnya:

- Ringkasan invoice di terminal (subtotal, diskon, PPN, total akhir).
- `invoice-<nomor>.html` — buka di browser, tombol Print buat simpan PDF.
- `invoice-<nomor>.json` — data invoice mentah, bisa dipakai ulang.

## Format file JSON

```json
{
  "nomor": "INV-2026-0001",
  "penjual": "Toko Kopi Ruang",
  "pembeli": "PT Maju Bersama",
  "tanggal": "2026-12-04",
  "jatuh_tempo": "2026-12-18",
  "diskon_persen": 10,
  "pakai_ppn": true,
  "catatan": "Pembayaran via transfer BCA.",
  "items": [
    { "deskripsi": "Paket kopi arabika 1 kg", "jumlah": 10, "harga_satuan": 150000 }
  ]
}
```

## Cara hitungnya

1. Subtotal = jumlah semua item (qty x harga satuan).
2. Diskon dipotong dulu dari subtotal.
3. PPN 11% dihitung dari (subtotal - diskon).
4. Total akhir = subtotal - diskon + PPN.

## File-file di folder ini

| File | Isi |
| --- | --- |
| `invoice.py` | Logika inti: item, hitungan, validasi, nomor invoice berikutnya |
| `cli.py` | Antarmuka terminal: dari JSON atau interaktif |
| `export.py` | Ekspor ke HTML (print/PDF) dan JSON |
| `sample-data.json` | Contoh data invoice |
| `test_invoice.py` | Tes otomatis |

## Tes otomatis

```bash
python3 invoice-generator/test_invoice.py
```

Dibuat oleh Muhammad Aditiya Fieri Gunawan.
