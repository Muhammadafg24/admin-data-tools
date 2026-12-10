# Kalkulator Lembur & Gaji (`kalkulator-lembur-gaji/`)

Halo, saya Aditiya. Tool ini saya bikin buat ngitung gaji bulanan karyawan lengkap dengan lembur, tunjangan, dan
potongan — buat admin HRD / usaha kecil yang masih ngitung gaji
pakai kalkulator HP satu-satu.

Tanpa install apa-apa, cuma Python 3 standar.

## Aturan yang dipakai

- Upah sejam = gaji pokok / 173 (Kepmenaker No. 102/MEN/VI/2004).
- Lembur hari kerja: jam ke-1 dibayar 1,5x upah/jam, jam berikutnya 2x.
- Lembur hari libur: 7 jam pertama 2x, jam ke-8 3x, jam ke-9 dst 4x.
- Potongan default: BPJS Kesehatan 1%, JHT 2%, Jaminan Pensiun 1%
  (semua dari gaji pokok).
- PPh 21: estimasi sederhana, 5% dari bruto di atas PTKP bulanan
  Rp4.500.000. Ini perkiraan cepat, bukan hitungan pajak resmi.

## Cara pakai

Dari file JSON (contohnya sudah ada di `sample-data.json`):

```bash
python3 kalkulator-lembur-gaji/cli.py kalkulator-lembur-gaji/sample-data.json
```

Ekspor rekap ke CSV:

```bash
python3 kalkulator-lembur-gaji/cli.py kalkulator-lembur-gaji/sample-data.json -o rekap-desember.csv
```

Atau isi satu karyawan lewat tanya jawab di terminal:

```bash
python3 kalkulator-lembur-gaji/cli.py --interaktif
```

Opsi lain: `--tanpa-bpjs` dan `--tanpa-pph21` buat matiin potongan.

## Format file JSON

```json
{
  "bulan": "Desember 2026",
  "karyawan": [
    {
      "nama": "Budi Santoso",
      "gaji_pokok": 4500000,
      "tunjangan": 500000,
      "lembur_kerja": [2, 3, 2],
      "lembur_libur": [8],
      "potongan_lain": 0
    }
  ]
}
```

- `lembur_kerja` / `lembur_libur`: list jumlah jam lembur per hari.
  Contoh `[2, 3]` = dua hari lembur, 2 jam dan 3 jam.
- `potongan_lain`: pinjaman atau potongan lain (nominal Rupiah).
- Opsional: `"tanpa_bpjs": true` atau `"tanpa_pph21": true` per karyawan.

## Hasilnya

- Rincian per karyawan di terminal: upah/jam, lembur, bruto,
  tiap potongan, dan gaji bersih.
- Rekap bulanan: total gaji pokok, total lembur, total bruto,
  total potongan, dan total yang dibayarkan.
- File CSV kalau pakai `-o` — tinggal buka di Excel / Google Sheets.

## Tes otomatis

```bash
python3 kalkulator-lembur-gaji/test_gaji.py
```

18 tes, mencakup tarif lembur hari kerja & libur, potongan BPJS,
PPh 21, rekap multi-karyawan, dan validasi input.

Dibuat oleh Muhammad Aditiya Fieri Gunawan.
