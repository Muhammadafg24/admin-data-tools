// Interaksi halaman: estimasi langsung, validasi form, susun pesan order, FAQ.
// Semua hitungan ada di kalkulasi.js biar bisa dites terpisah.

(function () {
  var K = window.Kalkulasi;

  var form = document.getElementById("form-order");
  var elNama = document.getElementById("nama");
  var elKontak = document.getElementById("kontak");
  var elLayanan = document.getElementById("layanan");
  var elBaris = document.getElementById("jumlah-baris");
  var elTenggat = document.getElementById("tenggat");
  var elCatatan = document.getElementById("catatan");
  var elEstimasi = document.getElementById("estimasi");
  var elError = document.getElementById("daftar-error");
  var elHasil = document.getElementById("hasil-pesan");
  var elTeksPesan = document.getElementById("teks-pesan");
  var elStatusSalin = document.getElementById("status-salin");

  function ambilOrder() {
    return {
      nama: elNama.value,
      kontak: elKontak.value,
      layanan: elLayanan.value,
      jumlahBaris: elBaris.value,
      tenggat: elTenggat.value,
      catatan: elCatatan.value,
    };
  }

  function tampilkanEstimasi() {
    var order = ambilOrder();
    if (!order.layanan || !order.jumlahBaris) {
      elEstimasi.innerHTML = "<p>Isi layanan dan jumlah baris, estimasinya muncul di sini.</p>";
      return null;
    }
    try {
      var e = K.hitungEstimasi(order);
      var rincian =
        "<p>" + e.layanan + " — " + e.jumlahBaris.toLocaleString("id-ID") + " baris, tenggat " + e.tenggat + "</p>" +
        "<p>Harga dasar: " + K.formatRupiah(e.hargaDasar);
      if (e.persenDiskon > 0) rincian += " · diskon volume " + e.persenDiskon + "%";
      if (e.pengaliTenggat > 1) rincian += " · pengali tenggat " + e.pengaliTenggat + "x";
      rincian += "</p><p class=\"total\">Estimasi: " + K.formatRupiah(e.total) + "</p>";
      elEstimasi.innerHTML = rincian;
      return e;
    } catch (err) {
      elEstimasi.innerHTML = "<p>" + err.message + "</p>";
      return null;
    }
  }

  [elLayanan, elBaris, elTenggat].forEach(function (el) {
    el.addEventListener("input", tampilkanEstimasi);
    el.addEventListener("change", tampilkanEstimasi);
  });

  // Tombol "Pilih layanan ini" di kartu layanan: isi form + gulir ke form.
  document.querySelectorAll("[data-pilih-layanan]").forEach(function (tombol) {
    tombol.addEventListener("click", function () {
      elLayanan.value = tombol.getAttribute("data-pilih-layanan");
      tampilkanEstimasi();
      document.getElementById("order").scrollIntoView({ behavior: "smooth" });
      elBaris.focus();
    });
  });

  form.addEventListener("submit", function (event) {
    event.preventDefault();
    var order = ambilOrder();
    var errors = K.validasiOrder(order);
    elError.innerHTML = errors.map(function (e) { return "<li>" + e + "</li>"; }).join("");
    if (errors.length > 0) {
      elHasil.hidden = true;
      return;
    }
    var estimasi = K.hitungEstimasi(order);
    elTeksPesan.value = K.buatPesanOrder(order, estimasi);
    elHasil.hidden = false;
    elStatusSalin.textContent = "";
    elHasil.scrollIntoView({ behavior: "smooth" });
  });

  document.getElementById("salin-pesan").addEventListener("click", function () {
    elTeksPesan.select();
    function berhasil() { elStatusSalin.textContent = "Tersalin, tinggal tempel."; }
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(elTeksPesan.value).then(berhasil, function () {
        document.execCommand("copy");
        berhasil();
      });
    } else {
      document.execCommand("copy");
      berhasil();
    }
  });

  // FAQ buka-tutup.
  document.querySelectorAll(".faq-tanya").forEach(function (tombol) {
    tombol.addEventListener("click", function () {
      var jawaban = tombol.nextElementSibling;
      var terbuka = tombol.getAttribute("aria-expanded") === "true";
      tombol.setAttribute("aria-expanded", String(!terbuka));
      jawaban.hidden = terbuka;
    });
  });
})();
