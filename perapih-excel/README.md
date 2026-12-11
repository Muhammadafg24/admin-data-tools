# Perapih Excel Multi-Sheet

Saya bikin ini buat ngerapihin file Excel yang isinya berantakan, apalagi yang sheet-nya banyak. Biasanya file dari toko / admin tuh gitu: header ada spasi, ada baris kosong, ada data dobel, tanggal formatnya campur-campur. Daripada dibenerin satu-satu di Excel, saya bikin alat ini aja.

## Cara pakai

Butuh Python 3.8 ke atas + library `openpyxl`:

```bash
pip install openpyxl
```

Rapihin satu file (hasilnya file baru, file lama nggak diubah):

```bash
python3 rapikan.py contoh-data-kotor.xlsx
```

Hasilnya: `contoh-data-kotor-rapi.xlsx`. Mau nama hasil sendiri:

```bash
python3 rapikan.py data-toko.xlsx -o data-toko-rapi.xlsx
```

## Yang saya rapikan (tiap sheet)

- Header jadi `snake_case` rapi, misal ` Nama Pelanggan ` jadi `nama_pelanggan`
- Spasi berlebih di tiap sel dirapikan
- Baris yang isinya kosong semua dihapus
- Baris duplikat dihapus
- Kolom tanggal (`tanggal`, `date`, `tgl`) diseragamkan ke format `YYYY-MM-DD`
- Header dibikin tebal + ada filter, baris header dibekukan, lebar kolom disesuaikan otomatis
- Ditambah sheet `Ringkasan` di depan: jumlah baris sebelum/sesudah per sheet, berapa baris kosong sama duplikat yang dihapus

## Contoh

File contoh kotor saya bikin lewat:

```bash
python3 buat_contoh.py
```

Isinya 3 sheet: `Pelanggan` (6 baris), `Penjualan` (5 baris), `Stok` (4 baris), lengkap sama duplikat, baris kosong, sama tanggal campur aduk.

Terus saya jalanin:

```bash
python3 rapikan.py contoh-data-kotor.xlsx
```

Hasilnya (beneran dari jalanin, bukan karangan):

```
Hasil disimpan: contoh-data-kotor-rapi.xlsx
  Pelanggan: 6 baris -> 4 baris (kosong dihapus: 1, duplikat dihapus: 1)
  Penjualan: 5 baris -> 3 baris (kosong dihapus: 1, duplikat dihapus: 1)
  Stok: 4 baris -> 3 baris (kosong dihapus: 0, duplikat dihapus: 1)
```

## File-file di sini

- `excel_tidy.py` — logika intinya (bisa dipakai ulang dari script lain)
- `rapikan.py` — CLI-nya, yang dijalanin dari terminal
- `buat_contoh.py` — bikin file contoh kotor buat nyoba
- `contoh-data-kotor.xlsx` — file contohnya
- `test_excel_tidy.py` — tes otomatis

## Tes otomatis

```bash
python3 test_excel_tidy.py
```

Hasil: **9 tes, semua lulus**. Yang dites: normalisasi header, rapihin teks, format tanggal (DD/MM/YYYY, DD-MM-YYYY, YYYY-MM-DD), duplikat + baris kosong dihapus, header + tanggal di file hasil, sheet Ringkasan, sama penolakan file yang bukan `.xlsx` atau nggak ada.

## Catatan

- File lama nggak pernah diubah, hasil selalu file baru.
- Yang dirapikan cuma isi data + header. Rumus Excel (formula) nggak ikut diproses — kalau file kamu banyak rumusnya, jangan pakai alat ini dulu.
- Kalau sheet kamu namanya `Ringkasan`, sheet itu bakal diganti sama ringkasan yang baru.
