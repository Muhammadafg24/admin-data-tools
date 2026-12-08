"""Tes otomatis Kalkulator Lembur & Gaji.

Jalankan:  python3 kalkulator-lembur-gaji/test_gaji.py
"""

import unittest

from gaji import (
    hitung_gaji,
    hitung_lembur_hari_kerja,
    hitung_lembur_hari_libur,
    hitung_pph21,
    hitung_total_lembur,
    rekap_bulanan,
    rupiah,
    upah_per_jam,
)


class TestUpahPerJam(unittest.TestCase):
    def test_pembagi_173(self):
        self.assertAlmostEqual(upah_per_jam(5_190_000), 30_000)

    def test_gaji_negatif_ditolak(self):
        with self.assertRaises(ValueError):
            upah_per_jam(-1000)


class TestLemburHariKerja(unittest.TestCase):
    def test_1_jam_dibayar_1_5x(self):
        self.assertAlmostEqual(hitung_lembur_hari_kerja(30_000, 1), 45_000)

    def test_2_jam_1_5x_plus_2x(self):
        # jam 1 = 1,5x, jam 2 = 2x  ->  3,5 x 30.000
        self.assertAlmostEqual(hitung_lembur_hari_kerja(30_000, 2), 105_000)

    def test_4_jam_maksimal(self):
        # 1,5x + 3 x 2x = 7,5 x 30.000
        self.assertAlmostEqual(hitung_lembur_hari_kerja(30_000, 4), 225_000)

    def test_lebih_dari_4_jam_ditolak(self):
        with self.assertRaises(ValueError):
            hitung_lembur_hari_kerja(30_000, 5)


class TestLemburHariLibur(unittest.TestCase):
    def test_7_jam_dibayar_2x(self):
        self.assertAlmostEqual(hitung_lembur_hari_libur(30_000, 7), 420_000)

    def test_8_jam_tambah_3x(self):
        # 7 x 2x + 1 x 3x = 17 x 30.000
        self.assertAlmostEqual(hitung_lembur_hari_libur(30_000, 8), 510_000)

    def test_9_jam_tambah_4x(self):
        # 7 x 2x + 3x + 4x = 21 x 30.000
        self.assertAlmostEqual(hitung_lembur_hari_libur(30_000, 9), 630_000)


class TestHitungGaji(unittest.TestCase):
    def test_tanpa_lembur_dan_tanpa_pph21(self):
        hasil = hitung_gaji({"nama": "Ani", "gaji_pokok": 4_000_000})
        self.assertAlmostEqual(hasil["total_lembur"], 0)
        self.assertAlmostEqual(hasil["bpjs_kesehatan"], 40_000)
        self.assertAlmostEqual(hasil["jht"], 80_000)
        self.assertAlmostEqual(hasil["jp"], 40_000)
        self.assertAlmostEqual(hasil["pph21"], 0)
        self.assertAlmostEqual(hasil["gaji_bersih"], 3_840_000)

    def test_dengan_lembur_dan_pph21(self):
        # pokok 6jt, tunjangan 500rb, lembur kerja 1 jam:
        # upah/jam = 6.000.000/173 = 34.682,08; lembur = 1,5x = 52.023,12
        # bruto = 6.552.023,12; pph21 = 5% x (6.552.023,12 - 4.500.000)
        hasil = hitung_gaji({
            "nama": "Budi", "gaji_pokok": 6_000_000,
            "tunjangan": 500_000, "lembur_kerja": [1],
        })
        self.assertAlmostEqual(hasil["total_lembur"], 52_023.12, places=1)
        self.assertAlmostEqual(hasil["pph21"], 102_601.16, places=1)
        self.assertAlmostEqual(
            hasil["gaji_bersih"],
            hasil["gaji_bruto"] - hasil["total_potongan"],
        )

    def test_nama_kosong_ditolak(self):
        with self.assertRaises(ValueError):
            hitung_gaji({"nama": "  ", "gaji_pokok": 4_000_000})

    def test_total_lembur_multi_hari(self):
        total = hitung_total_lembur(5_190_000, [2, 1], [8])
        # kerja: (1,5+2)x + 1,5x = 5x ; libur: 17x ; total 22 x 30.000
        self.assertAlmostEqual(total, 660_000)


class TestRekapDanFormat(unittest.TestCase):
    def test_rekap_dua_karyawan(self):
        hasil, total = rekap_bulanan([
            {"nama": "A", "gaji_pokok": 4_000_000},
            {"nama": "B", "gaji_pokok": 5_000_000},
        ])
        self.assertEqual(total["jumlah_karyawan"], 2)
        self.assertAlmostEqual(total["total_gaji_pokok"], 9_000_000)
        self.assertAlmostEqual(
            total["total_bersih"],
            sum(h["gaji_bersih"] for h in hasil),
        )

    def test_karyawan_error_tidak_menggagalkan_rekap(self):
        hasil, total = rekap_bulanan([
            {"nama": "A", "gaji_pokok": 4_000_000},
            {"nama": "Rusak", "gaji_pokok": -100},
        ])
        self.assertEqual(total["jumlah_karyawan"], 1)
        self.assertEqual(len(total["error"]), 1)

    def test_format_rupiah(self):
        self.assertEqual(rupiah(1_500_000), "Rp1.500.000")


class TestPph21(unittest.TestCase):
    def test_di_bawah_ptkp_nol(self):
        self.assertEqual(hitung_pph21(4_500_000), 0)

    def test_di_atas_ptkp_5_persen(self):
        self.assertAlmostEqual(hitung_pph21(5_500_000), 50_000)


if __name__ == "__main__":
    unittest.main(verbosity=2)
