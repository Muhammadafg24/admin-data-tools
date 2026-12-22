# Rekap Absensi Karyawan

Saya bikin ini karena rekap absensi manual itu makan waktu: ngecek siapa telat, siapa lembur, siapa izin, satu-satu dari catatan harian. Alat ini baca file CSV absensi, terus langsung jadi rekap per karyawan.

## Cara pakai

```bash
python3 rekap-absensi/cli.py rekap-absensi/sample-absensi.csv
```

Hasilnya ringkasan di terminal, plus file `rekap-absensi.csv`. Kalau ada baris yang bermasalah, saya tulis juga `laporan-error-absensi.csv` isinya nomor baris + masalahnya, jadi tinggal diperbaiki di sumbernya.

Aturannya bisa diganti lewat argumen:

```bash
python3 rekap-absensi/cli.py absensi.csv --jam-masuk 07:30 --jam-pulang 16:30 --toleransi 10 -o rekap-desember.csv
```

## Format file masukannya

Kolomnya: `nama,tanggal,status,jam_masuk,jam_pulang`

- `status` pilihannya: `hadir`, `izin`, `sakit`, `cuti`, `alfa`. Jam cuma wajib kalau `hadir`.
- Tanggal boleh `2026-12-01` atau `01/12/2026`.
- Jam boleh `08:05` atau `8.05`, soalnya di Indonesia nulis jam pakai titik itu umum.
- Pemisah titik koma khas Excel Indonesia juga saya terima.

## Yang dihitung

- Telat: masuk lewat dari jam standar + toleransi (bawaan 15 menit). Masuk 08:10 dengan standar 08:00 masih saya anggap aman.
- Pulang cepat dan lembur, dihitung dari jam pulang standar.
- Total jam kerja, sudah dikurangi istirahat 1 jam.
- Per karyawan: jumlah hadir/izin/sakit/cuti/alfa, hari telat, total telat, total lembur, total jam kerja, rata-rata jam masuk.

Baris yang salah saya pisahkan, bukan saya buang diam-diam: duplikat nama+tanggal, jam pulang sebelum jam masuk, tanggal nggak masuk akal, jam kosong padahal hadir, status nggak dikenal — semua masuk laporan error.

## Tes

```bash
python3 rekap-absensi/test_absensi.py
```

Cuma Python standar, nggak perlu install apa-apa.
