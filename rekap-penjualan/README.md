# Rekap Penjualan

Saya bikin ini buat admin toko / UMKM yang catatan penjualannya masih di CSV atau hasil ekspor Excel, terus tiap akhir bulan harus rekap manual: omzet berapa, produk apa yang paling laku, kategori mana yang paling gede. Alat ini baca CSV-nya, langsung jadi ringkasan.

## Cara pakai

```bash
python3 cli.py sample-penjualan.csv
python3 cli.py data-penjualan.csv --md laporan.md --csv rekap-kategori.csv --top 10
```

Format CSV-nya:

```csv
tanggal,produk,kategori,qty,harga_satuan,diskon_persen
2026-12-01,Kopi Arabika 200g,Minuman,3,85000,0
02/12/2026,Teh Melati 100g,Minuman,5,32000,10
```

Kolom `diskon_persen` boleh nggak ada. Tanggal boleh `2026-12-01` atau `02/12/2026`. Angka boleh ditulis `85000`, `85.000`, atau `Rp85.000`. Pemisah titik koma khas Excel Indonesia juga saya deteksi otomatis.

## Yang dihitung

- Total transaksi valid, total qty, omzet setelah diskon, rata-rata per transaksi
- Omzet + qty per kategori, per produk, dan per bulan
- Produk terlaris dari sisi omzet dan dari sisi qty (sering beda, makanya saya pisah)
- Ekspor laporan Markdown (enak ditempel ke laporan bulanan) sama rekap kategori CSV

Baris yang bermasalah nggak saya buang diam-diam: tanggal salah, qty 0, produk kosong, diskon lewat 100% — semuanya saya laporkan pakai nomor barisnya, dan nggak ikut dihitung. Jadi kalau omzetnya beda dari catatan, ketahuan baris mana yang perlu dibenerin.

Di contoh data: 10 transaksi valid, 3 baris bermasalah, omzet Rp2.013.400, terlaris omzet Kopi Arabika 200g, terlaris qty Keripik Singkong.

## Tes

```bash
python3 test_penjualan.py
```

20 tes, pakai Python standar aja, nggak usah install apa-apa.
