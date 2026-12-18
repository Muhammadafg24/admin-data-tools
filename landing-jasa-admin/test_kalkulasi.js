// Tes logika estimasi & validasi. Jalanin: node test_kalkulasi.js
const assert = require("assert");
const K = require("./kalkulasi.js");

let lolos = 0;
function tes(nama, fn) {
  fn();
  lolos++;
  console.log("OK  " + nama);
}

tes("harga minimum kepakai buat data sedikit", () => {
  const e = K.hitungEstimasi({ layanan: "input-data", jumlahBaris: 100, tenggat: "santai" });
  assert.strictEqual(e.hargaDasar, 50000);
  assert.strictEqual(e.total, 50000);
});

tes("500 baris input data: dasar 125rb, diskon 5%", () => {
  const e = K.hitungEstimasi({ layanan: "input-data", jumlahBaris: 500, tenggat: "santai" });
  assert.strictEqual(e.hargaDasar, 125000);
  assert.strictEqual(e.persenDiskon, 5);
  assert.strictEqual(e.total, 119000); // 125000 * 0,95 = 118750 -> dibulatkan 119000
});

tes("tenggat kilat ngali 1,8", () => {
  const e = K.hitungEstimasi({ layanan: "validasi-data", jumlahBaris: 1000, tenggat: "kilat" });
  // dasar 200rb, diskon 10% -> 180rb, x1,8 -> 324rb
  assert.strictEqual(e.total, 324000);
});

tes("diskon volume bertingkat", () => {
  assert.strictEqual(K.persenDiskon(499), 0);
  assert.strictEqual(K.persenDiskon(500), 5);
  assert.strictEqual(K.persenDiskon(1000), 10);
  assert.strictEqual(K.persenDiskon(2000), 15);
  assert.strictEqual(K.persenDiskon(5000), 20);
});

tes("layanan/tenggat/baris ngawur ditolak", () => {
  assert.throws(() => K.hitungEstimasi({ layanan: "ngawur", jumlahBaris: 10, tenggat: "santai" }));
  assert.throws(() => K.hitungEstimasi({ layanan: "input-data", jumlahBaris: 10, tenggat: "ngawur" }));
  assert.throws(() => K.hitungEstimasi({ layanan: "input-data", jumlahBaris: 0, tenggat: "santai" }));
  assert.throws(() => K.hitungEstimasi({ layanan: "input-data", jumlahBaris: 200000, tenggat: "santai" }));
});

tes("format rupiah pakai titik ribuan", () => {
  assert.strictEqual(K.formatRupiah(1500000), "Rp1.500.000");
  assert.strictEqual(K.formatRupiah(50000), "Rp50.000");
});

tes("validasi: order bener lolos, kontak ngawur ketangkep", () => {
  const bagus = { nama: "Budi", kontak: "081234567890", layanan: "input-data", jumlahBaris: 500, tenggat: "normal", catatan: "" };
  assert.deepStrictEqual(K.validasiOrder(bagus), []);
  const jelek = { ...bagus, nama: "Bo", kontak: "halo", layanan: "", jumlahBaris: 0 };
  assert.strictEqual(K.validasiOrder(jelek).length, 4);
  const email = { ...bagus, kontak: "budi@contoh.co.id" };
  assert.deepStrictEqual(K.validasiOrder(email), []);
});

tes("pesan order isinya lengkap", () => {
  const order = { nama: "Budi", kontak: "081234567890", layanan: "rapikan-excel", jumlahBaris: 500, tenggat: "cepat", catatan: "dari foto struk" };
  const pesan = K.buatPesanOrder(order, K.hitungEstimasi(order));
  assert.ok(pesan.includes("Budi"));
  assert.ok(pesan.includes("Merapikan Excel"));
  assert.ok(pesan.includes("500 baris"));
  assert.ok(pesan.includes("dari foto struk"));
  assert.ok(/Rp[\d.]+/.test(pesan));
});

console.log("\n" + lolos + " tes lolos semua.");
