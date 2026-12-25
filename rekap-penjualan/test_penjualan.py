#!/usr/bin/env python3
import unittest
from pathlib import Path

from penjualan import (baca_csv, format_rupiah, laporan_markdown,
                       parse_angka, parse_tanggal, rekap_kategori_csv, ringkas)

HEADER = "tanggal,produk,kategori,qty,harga_satuan,diskon_persen\n"


class TestParse(unittest.TestCase):
    def test_tanggal_iso(self):
        self.assertEqual(str(parse_tanggal("2026-12-01")), "2026-12-01")

    def test_tanggal_indonesia(self):
        self.assertEqual(str(parse_tanggal("02/12/2026")), "2026-12-02")

    def test_tanggal_salah(self):
        self.assertIsNone(parse_tanggal("2026-13-40"))

    def test_angka_ribuan(self):
        self.assertEqual(parse_angka("1.500.000"), 1500000)

    def test_angka_rupiah_desimal(self):
        self.assertEqual(parse_angka("Rp1.500.000,50"), 1500000.5)

    def test_angka_salah(self):
        self.assertIsNone(parse_angka("abc"))

    def test_format_rupiah(self):
        self.assertEqual(format_rupiah(1500000), "Rp1.500.000")


class TestBaca(unittest.TestCase):
    def test_diskon_dihitung(self):
        trx, err = baca_csv(HEADER + "2026-12-01,A,Minuman,2,100000,10\n")
        self.assertEqual(err, [])
        self.assertEqual(trx[0]["subtotal"], 180000)

    def test_tanpa_diskon(self):
        trx, _ = baca_csv("tanggal,produk,kategori,qty,harga_satuan\n"
                          "2026-12-01,A,Minuman,1,50000\n")
        self.assertEqual(trx[0]["subtotal"], 50000)

    def test_baris_error_dipisah(self):
        trx, err = baca_csv(HEADER + "2026-12-01,A,Minuman,0,1000,0\n"
                                     "2026-12-02,B,Minuman,1,1000,0\n")
        self.assertEqual(len(trx), 1)
        self.assertEqual(err[0]["baris"], 2)

    def test_kolom_hilang(self):
        trx, err = baca_csv("tanggal,produk\n2026-12-01,A\n")
        self.assertEqual(trx, [])
        self.assertIn("kolom wajib", err[0]["error"])

    def test_pemisah_titik_koma(self):
        trx, err = baca_csv("tanggal;produk;kategori;qty;harga_satuan\n"
                            "2026-12-01;A;Minuman;2;10000\n")
        self.assertEqual(len(trx), 1)
        self.assertEqual(err, [])

    def test_diskon_lewat_100_error(self):
        _, err = baca_csv(HEADER + "2026-12-01,A,Minuman,1,1000,150\n")
        self.assertEqual(len(err), 1)


class TestRingkas(unittest.TestCase):
    def setUp(self):
        teks = (Path(__file__).parent / "sample-penjualan.csv").read_text()
        self.trx, self.err = baca_csv(teks)
        self.r = ringkas(self.trx)

    def test_jumlah_valid_dan_error(self):
        self.assertEqual(len(self.trx), 10)
        self.assertEqual(len(self.err), 3)

    def test_omzet(self):
        # hitung manual dari sample
        self.assertEqual(round(self.r["omzet"]), 2013400)

    def test_total_qty(self):
        self.assertEqual(self.r["total_qty"], 50)

    def test_terlaris(self):
        self.assertEqual(self.r["produk_terlaris_omzet"], "Kopi Arabika 200g")
        self.assertEqual(self.r["produk_terlaris_qty"], "Keripik Singkong")

    def test_per_kategori_urut_omzet(self):
        self.assertEqual(list(self.r["per_kategori"])[0], "Minuman")

    def test_laporan_markdown(self):
        md = laporan_markdown(self.r, self.err)
        self.assertIn("Rp2.013.400", md)
        self.assertIn("Baris Bermasalah (3)", md)

    def test_rekap_csv(self):
        csv_teks = rekap_kategori_csv(self.r)
        self.assertTrue(csv_teks.startswith("kategori,transaksi,qty,omzet"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
