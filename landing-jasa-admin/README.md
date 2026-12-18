# Landing Page Jasa Admin & Data

Saya bikin halaman ini buat nawarin jasa admin dan olah data saya: input data, merapikan Excel/CSV, cek validasi data, sama rekap laporan bulanan. Calon klien bisa lihat layanan, cara saya ngitung harga, terus langsung isi form order dan dapat estimasi harganya di tempat — nggak perlu nunggu saya balas chat dulu cuma buat tahu kisaran harga.

## Cara jalanin

Nggak usah install apa-apa, ini HTML/CSS/JS biasa. Tinggal buka `index.html` di browser, atau kalau mau pakai server lokal:

```bash
cd landing-jasa-admin
python3 -m http.server 8000
# buka http://localhost:8000
```

## Isinya apa aja

- `index.html` — halamannya: hero, 4 kartu layanan, penjelasan harga, cara kerja, form order, FAQ.
- `style.css` — tampilannya, responsif buat HP.
- `kalkulasi.js` — logika hitung estimasi + validasi form. Ini otaknya, dipakai bareng halaman dan tes.
- `app.js` — interaksi halamannya: estimasi muncul langsung pas form diisi, tombol "Pilih layanan ini" ngisi form otomatis, FAQ buka-tutup, tombol salin pesan order.
- `test_kalkulasi.js` — tes otomatis buat logika hitungnya.

## Cara harga dihitung

Saya buka rumusnya di halaman biar adil: harga dasar per 100 baris (ada harga minimum per layanan), diskon volume 5-20% buat data 500 baris ke atas, terus pengali tenggat — santai normal, normal +15%, cepat 1-2 hari +40%, kilat hari ini juga +80%. Hasilnya dibulatkan ke ribuan terdekat.

Contoh: input data 500 baris tenggat santai = dasar Rp125.000, diskon 5%, total **Rp119.000**.

Mau ganti harga? Ubah angka di `kalkulasi.js` bagian `LAYANAN` dan `TENGGAT`, halaman sama tesnya ikut berubah karena pakai sumber yang sama.

## Catatan jujur

Form ordernya nggak ngirim data ke server mana pun. Isiannya cuma dipakai buat ngitung estimasi dan nyusun pesan order yang bisa disalin, terus ditempel ke WhatsApp/email. Nomor tujuan sengaja nggak saya tulis di halaman contoh ini — kalau mau dipakai beneran, tinggal tambah tombol kirim ke nomor sendiri di `app.js`.

## Tes

```bash
node test_kalkulasi.js
```

8 tes: harga minimum, diskon volume, pengali tenggat, penolakan input ngawur, format rupiah, validasi form, sama isi pesan order.
