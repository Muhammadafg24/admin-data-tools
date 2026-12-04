#!/usr/bin/env python3
"""Tes otomatis buat Invoice Generator.

Jalankan dari folder invoice-generator:
    python3 test_invoice.py
"""

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from export import ekspor_html, ekspor_json
from invoice import (
    Invoice,
    InvoiceError,
    format_rupiah,
    nomor_invoice_berikutnya,
)


class TestInvoiceItem(unittest.TestCase):
    def test_total_item(self):
        inv = Invoice(nomor="INV-1", penjual="A", pembeli="B")
        inv.tambah_item("Kopi", 10, 150000)
        self.assertEqual(inv.items[0].total, 1500000)

    def test_item_tanpa_deskripsi_ditolak(self):
        inv = Invoice(nomor="INV-1", penjual="A", pembeli="B")
        with self.assertRaises(InvoiceError):
            inv.tambah_item("", 1, 1000)

    def test_jumlah_nol_ditolak(self):
        inv = Invoice(nomor="INV-1", penjual="A", pembeli="B")
        with self.assertRaises(InvoiceError):
            inv.tambah_item("Kopi", 0, 1000)

    def test_harga_negatif_ditolak(self):
        inv = Invoice(nomor="INV-1", penjual="A", pembeli="B")
        with self.assertRaises(InvoiceError):
            inv.tambah_item("Kopi", 1, -500)


class TestHitungan(unittest.TestCase):
    def _buat(self, **kw):
        inv = Invoice(nomor="INV-1", penjual="A", pembeli="B", **kw)
        inv.tambah_item("Barang A", 2, 100000)
        inv.tambah_item("Barang B", 1, 50000)
        return inv  # subtotal 250.000

    def test_subtotal(self):
        self.assertEqual(self._buat().subtotal, 250000)

    def test_ppn_11_persen(self):
        self.assertEqual(self._buat().ppn_rupiah, 27500)
        self.assertEqual(self._buat().total_akhir, 277500)

    def test_tanpa_ppn(self):
        inv = self._buat(pakai_ppn=False)
        self.assertEqual(inv.ppn_rupiah, 0)
        self.assertEqual(inv.total_akhir, 250000)

    def test_diskon_dulu_baru_ppn(self):
        # diskon 10% dari 250.000 = 25.000; PPN 11% dari 225.000 = 24.750
        inv = self._buat(diskon_persen=10)
        self.assertEqual(inv.diskon_rupiah, 25000)
        self.assertEqual(inv.ppn_rupiah, 24750)
        self.assertEqual(inv.total_akhir, 249750)

    def test_diskon_lebih_dari_100_ditolak(self):
        with self.assertRaises(InvoiceError):
            self._buat(diskon_persen=101)


class TestValidasi(unittest.TestCase):
    def test_nomor_invoice_pendek_ditolak(self):
        with self.assertRaises(InvoiceError):
            Invoice(nomor="AB", penjual="A", pembeli="B")

    def test_tanggal_salah_format_ditolak(self):
        with self.assertRaises(InvoiceError):
            Invoice(nomor="INV-1", penjual="A", pembeli="B", tanggal="04/12/2026")

    def test_penjual_kosong_ditolak(self):
        with self.assertRaises(InvoiceError):
            Invoice(nomor="INV-1", penjual="", pembeli="B")


class TestUtil(unittest.TestCase):
    def test_format_rupiah(self):
        self.assertEqual(format_rupiah(1500000), "Rp1.500.000")
        self.assertEqual(format_rupiah(0), "Rp0")

    def test_nomor_berikutnya(self):
        self.assertEqual(
            nomor_invoice_berikutnya("INV-2026-0042"), "INV-2026-0043"
        )
        self.assertEqual(nomor_invoice_berikutnya("INV-9"), "INV-10")


class TestEkspor(unittest.TestCase):
    def test_ekspor_html_dan_json(self):
        inv = Invoice(
            nomor="INV-2026-0001",
            penjual="Toko Kopi Ruang",
            pembeli="PT Maju Bersama",
            diskon_persen=10,
        )
        inv.tambah_item("Kopi", 10, 150000)
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            html_path = ekspor_html(inv, folder / "inv.html")
            json_path = ekspor_json(inv, folder / "inv.json")
            self.assertIn("Rp1.498.500", html_path.read_text(encoding="utf-8"))
            data = json.loads(json_path.read_text(encoding="utf-8"))
            self.assertEqual(data["total_akhir"], 1498500)


if __name__ == "__main__":
    unittest.main(verbosity=2)
