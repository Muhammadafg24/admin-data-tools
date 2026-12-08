"""Logika inti Kalkulator Lembur & Gaji.

Aturan tarif lembur mengikuti Kepmenaker No. 102/MEN/VI/2004:
- Upah sejam = gaji pokok / 173.
- Hari kerja biasa: jam lembur ke-1 dibayar 1,5x upah/jam,
  jam ke-2 dan seterusnya 2x upah/jam.
- Hari libur / istirahat mingguan: 7 jam pertama 2x, jam ke-8 3x,
  jam ke-9 dan seterusnya 4x upah/jam.

Potongan default (bisa diubah di config / file JSON):
- BPJS Kesehatan karyawan: 1% dari gaji pokok.
- JHT (BPJS Ketenagakerjaan): 2% dari gaji pokok.
- Jaminan Pensiun: 1% dari gaji pokok.
- PPh 21: estimasi sederhana, 5% dari penghasilan bruto di atas
  PTKP bulanan Rp4.500.000. Ini BUKAN hitungan pajak resmi —
  buat perkiraan cepat aja, pajak asli tetap ikut aturan DJP.
"""

PEMBAGI_UPAH_JAM = 173
PTKP_BULANAN = 4_500_000
TARIF_PPH21 = 0.05

POTONGAN_DEFAULT = {
    "bpjs_kesehatan_pct": 0.01,
    "jht_pct": 0.02,
    "jp_pct": 0.01,
}


def rupiah(nilai):
    """Format angka jadi string Rupiah, misal 1500000 -> 'Rp1.500.000'."""
    return "Rp{:,.0f}".format(nilai).replace(",", ".")


def upah_per_jam(gaji_pokok):
    """Upah satu jam kerja dari gaji pokok bulanan."""
    if gaji_pokok < 0:
        raise ValueError("Gaji pokok tidak boleh negatif.")
    return gaji_pokok / PEMBAGI_UPAH_JAM


def hitung_lembur_hari_kerja(upah_jam, jam_lembur):
    """Bayaran lembur di hari kerja biasa.

    Jam ke-1: 1,5x. Jam ke-2 dst: 2x per jam.
    """
    if jam_lembur < 0:
        raise ValueError("Jam lembur tidak boleh negatif.")
    if jam_lembur > 4:
        raise ValueError("Lembur hari kerja maksimal 4 jam per hari.")
    if jam_lembur == 0:
        return 0
    total = 1.5 * upah_jam
    if jam_lembur > 1:
        total += (jam_lembur - 1) * 2 * upah_jam
    return total


def hitung_lembur_hari_libur(upah_jam, jam_lembur):
    """Bayaran lembur di hari libur / istirahat mingguan.

    7 jam pertama: 2x. Jam ke-8: 3x. Jam ke-9 dst: 4x per jam.
    """
    if jam_lembur < 0:
        raise ValueError("Jam lembur tidak boleh negatif.")
    if jam_lembur > 12:
        raise ValueError("Lembur hari libur maksimal 12 jam per hari.")
    if jam_lembur == 0:
        return 0
    total = min(jam_lembur, 7) * 2 * upah_jam
    if jam_lembur > 7:
        total += 3 * upah_jam
    if jam_lembur > 8:
        total += (jam_lembur - 8) * 4 * upah_jam
    return total


def hitung_total_lembur(gaji_pokok, lembur_kerja, lembur_libur):
    """Total bayaran lembur sebulan.

    lembur_kerja dan lembur_libur berupa list jumlah jam per hari,
    misal [2, 3] = dua hari lembur, masing-masing 2 dan 3 jam.
    """
    upah_jam = upah_per_jam(gaji_pokok)
    total = 0
    for jam in lembur_kerja:
        total += hitung_lembur_hari_kerja(upah_jam, jam)
    for jam in lembur_libur:
        total += hitung_lembur_hari_libur(upah_jam, jam)
    return total


def hitung_pph21(gaji_bruto):
    """Estimasi PPh 21 bulanan: 5% dari bruto di atas PTKP."""
    if gaji_bruto <= PTKP_BULANAN:
        return 0
    return (gaji_bruto - PTKP_BULANAN) * TARIF_PPH21


def hitung_gaji(karyawan):
    """Hitung gaji satu karyawan dari dict datanya.

    Kunci wajib: nama, gaji_pokok.
    Kunci opsional: tunjangan (default 0), lembur_kerja (list jam),
    lembur_libur (list jam), potongan_lain (nominal, default 0),
    tanpa_bpjs (bool, default False), tanpa_pph21 (bool, default False).

    Mengembalikan dict berisi semua komponen dan gaji bersih.
    """
    nama = str(karyawan.get("nama", "")).strip()
    if not nama:
        raise ValueError("Nama karyawan wajib diisi.")
    gaji_pokok = karyawan.get("gaji_pokok")
    if gaji_pokok is None:
        raise ValueError(f"Gaji pokok {nama} wajib diisi.")
    if gaji_pokok < 0:
        raise ValueError(f"Gaji pokok {nama} tidak boleh negatif.")
    tunjangan = karyawan.get("tunjangan", 0)
    if tunjangan < 0:
        raise ValueError(f"Tunjangan {nama} tidak boleh negatif.")
    potongan_lain = karyawan.get("potongan_lain", 0)
    if potongan_lain < 0:
        raise ValueError(f"Potongan lain {nama} tidak boleh negatif.")

    lembur_kerja = karyawan.get("lembur_kerja", []) or []
    lembur_libur = karyawan.get("lembur_libur", []) or []
    total_lembur = hitung_total_lembur(gaji_pokok, lembur_kerja, lembur_libur)

    gaji_bruto = gaji_pokok + tunjangan + total_lembur

    if karyawan.get("tanpa_bpjs"):
        bpjs_kesehatan = jht = jp = 0
    else:
        bpjs_kesehatan = gaji_pokok * POTONGAN_DEFAULT["bpjs_kesehatan_pct"]
        jht = gaji_pokok * POTONGAN_DEFAULT["jht_pct"]
        jp = gaji_pokok * POTONGAN_DEFAULT["jp_pct"]
    pph21 = 0 if karyawan.get("tanpa_pph21") else hitung_pph21(gaji_bruto)

    total_potongan = bpjs_kesehatan + jht + jp + pph21 + potongan_lain
    gaji_bersih = gaji_bruto - total_potongan

    return {
        "nama": nama,
        "gaji_pokok": gaji_pokok,
        "tunjangan": tunjangan,
        "upah_per_jam": upah_per_jam(gaji_pokok),
        "jam_lembur_kerja": sum(lembur_kerja),
        "jam_lembur_libur": sum(lembur_libur),
        "total_lembur": total_lembur,
        "gaji_bruto": gaji_bruto,
        "bpjs_kesehatan": bpjs_kesehatan,
        "jht": jht,
        "jp": jp,
        "pph21": pph21,
        "potongan_lain": potongan_lain,
        "total_potongan": total_potongan,
        "gaji_bersih": gaji_bersih,
    }


def rekap_bulanan(daftar_karyawan):
    """Rekap gaji sebulan untuk banyak karyawan.

    Mengembalikan (list hasil per karyawan, dict total).
    Karyawan yang datanya error tetap dicatat di 'error'.
    """
    hasil = []
    error = []
    for karyawan in daftar_karyawan:
        try:
            hasil.append(hitung_gaji(karyawan))
        except ValueError as exc:
            error.append({"nama": karyawan.get("nama", "?"), "error": str(exc)})
    total = {
        "jumlah_karyawan": len(hasil),
        "total_gaji_pokok": sum(h["gaji_pokok"] for h in hasil),
        "total_lembur": sum(h["total_lembur"] for h in hasil),
        "total_bruto": sum(h["gaji_bruto"] for h in hasil),
        "total_potongan": sum(h["total_potongan"] for h in hasil),
        "total_bersih": sum(h["gaji_bersih"] for h in hasil),
        "error": error,
    }
    return hasil, total
