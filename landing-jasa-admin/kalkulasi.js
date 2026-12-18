// Logika hitung estimasi harga jasa admin & data.
// Dipakai bareng oleh halaman (app.js) dan tes (test_kalkulasi.js),
// jadi angka yang dites sama persis dengan angka yang dilihat pengunjung.

const LAYANAN = {
  "input-data": { nama: "Input Data ke Excel / Sheets", hargaPer100: 25000, minimum: 50000 },
  "rapikan-excel": { nama: "Merapikan Excel / CSV Berantakan", hargaPer100: 30000, minimum: 75000 },
  "validasi-data": { nama: "Cek & Validasi Data (duplikat, format salah)", hargaPer100: 20000, minimum: 50000 },
  "rekap-laporan": { nama: "Rekap & Laporan Bulanan", hargaPer100: 35000, minimum: 100000 },
};

// Pengali berdasarkan tenggat. Makin mepet, makin mahal.
const TENGGAT = {
  santai: { nama: "Santai (5-7 hari)", pengali: 1 },
  normal: { nama: "Normal (3-4 hari)", pengali: 1.15 },
  cepat: { nama: "Cepat (1-2 hari)", pengali: 1.4 },
  kilat: { nama: "Kilat (hari ini juga)", pengali: 1.8 },
};

function bulatkanKeRibuan(angka) {
  return Math.round(angka / 1000) * 1000;
}

// Diskon volume: makin banyak baris, harga per barisnya makin turun.
function persenDiskon(jumlahBaris) {
  if (jumlahBaris >= 5000) return 20;
  if (jumlahBaris >= 2000) return 15;
  if (jumlahBaris >= 1000) return 10;
  if (jumlahBaris >= 500) return 5;
  return 0;
}

function hitungEstimasi({ layanan, jumlahBaris, tenggat }) {
  const info = LAYANAN[layanan];
  if (!info) throw new Error("Layanan tidak dikenal: " + layanan);
  const infoTenggat = TENGGAT[tenggat];
  if (!infoTenggat) throw new Error("Tenggat tidak dikenal: " + tenggat);

  const baris = Number(jumlahBaris);
  if (!Number.isFinite(baris) || baris <= 0) {
    throw new Error("Jumlah baris harus angka lebih dari 0");
  }
  if (baris > 100000) {
    throw new Error("Jumlah baris di atas 100.000, lebih baik diskusi dulu biar harganya adil");
  }

  const hargaDasar = Math.max(info.minimum, (baris / 100) * info.hargaPer100);
  const diskon = persenDiskon(baris);
  const setelahDiskon = hargaDasar * (1 - diskon / 100);
  const total = bulatkanKeRibuan(setelahDiskon * infoTenggat.pengali);

  return {
    layanan: info.nama,
    jumlahBaris: baris,
    tenggat: infoTenggat.nama,
    hargaDasar: bulatkanKeRibuan(hargaDasar),
    persenDiskon: diskon,
    pengaliTenggat: infoTenggat.pengali,
    total,
  };
}

function formatRupiah(angka) {
  return "Rp" + Math.round(angka).toString().replace(/\B(?=(\d{3})+(?!\d))/g, ".");
}

// Validasi form order. Balikannya daftar pesan error, kosong kalau aman.
function validasiOrder({ nama, kontak, layanan, jumlahBaris, tenggat, catatan }) {
  const errors = [];
  if (!nama || nama.trim().length < 3) errors.push("Nama minimal 3 huruf ya.");
  const kontakBersih = (kontak || "").replace(/[\s-]/g, "");
  const kontakValid =
    /^(\+62|62|0)8\d{8,12}$/.test(kontakBersih) ||
    /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(kontakBersih);
  if (!kontakValid) errors.push("Kontak isi nomor WA aktif atau email yang benar ya.");
  if (!LAYANAN[layanan]) errors.push("Pilih layanannya dulu.");
  const baris = Number(jumlahBaris);
  if (!Number.isFinite(baris) || baris <= 0) errors.push("Jumlah baris/data harus lebih dari 0.");
  if (baris > 100000) errors.push("Di atas 100.000 baris, tulis di catatan biar saya hitung manual.");
  if (!TENGGAT[tenggat]) errors.push("Pilih tenggatnya dulu.");
  if (catatan && catatan.length > 500) errors.push("Catatan maksimal 500 karakter.");
  return errors;
}

function buatPesanOrder(order, estimasi) {
  const baris = [
    "Halo, saya " + order.nama.trim() + ".",
    "Saya mau pesan jasa: " + estimasi.layanan,
    "Jumlah data: " + estimasi.jumlahBaris.toLocaleString("id-ID") + " baris",
    "Tenggat: " + estimasi.tenggat,
    "Estimasi dari website: " + formatRupiah(estimasi.total),
    "Kontak saya: " + order.kontak.trim(),
  ];
  if (order.catatan && order.catatan.trim()) {
    baris.push("Catatan: " + order.catatan.trim());
  }
  baris.push("Boleh info langkah selanjutnya? Terima kasih.");
  return baris.join("\n");
}

const api = { LAYANAN, TENGGAT, hitungEstimasi, formatRupiah, validasiOrder, buatPesanOrder, persenDiskon };

if (typeof module !== "undefined" && module.exports) {
  module.exports = api;
}
if (typeof window !== "undefined") {
  window.Kalkulasi = api;
}
