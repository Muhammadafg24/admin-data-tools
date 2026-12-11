"""Tes otomatis Perapih Excel.

Jalanin: python3 test_excel_tidy.py
Semua tes harus lulus sebelum push ke GitHub.
"""

import os
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from openpyxl import Workbook, load_workbook

from excel_tidy import (
    coba_jadi_tanggal,
    normalisasi_header,
    rapikan_teks,
    rapikan_workbook,
)


def _workbook_kotor(path: Path) -> None:
    wb = Workbook()
    ws = wb.active
    ws.title = "Pelanggan"
    ws.append([" Nama Pelanggan ", "No.HP", "Tanggal Daftar"])
    ws.append([" Budi  Santoso ", "081234567890", "05/01/2026"])
    ws.append(["Budi Santoso", "081234567890", "05/01/2026"])  # duplikat
    ws.append([None, None, None])  # baris kosong
    ws.append(["Siti Aminah", "081298765432", "2026-01-06"])
    wb.save(path)


class TestHeaderDanTeks(unittest.TestCase):
    def test_normalisasi_header(self):
        self.assertEqual(normalisasi_header(" Nama Pelanggan "), "nama_pelanggan")
        self.assertEqual(normalisasi_header("No.HP"), "no_hp")
        self.assertEqual(normalisasi_header("Tanggal  Daftar"), "tanggal_daftar")
        self.assertEqual(normalisasi_header(None), "")

    def test_rapikan_teks(self):
        self.assertEqual(rapikan_teks(" Budi  Santoso "), "Budi Santoso")
        self.assertEqual(rapikan_teks(15000), 15000)  # angka nggak diubah
        self.assertEqual(rapikan_teks(None), None)


class TestTanggal(unittest.TestCase):
    def test_format_tanggal_dikenali(self):
        # Hitungan tangan: semua ini harus jadi date(2026, 1, 5)
        self.assertEqual(coba_jadi_tanggal("05/01/2026"), date(2026, 1, 5))
        self.assertEqual(coba_jadi_tanggal("05-01-2026"), date(2026, 1, 5))
        self.assertEqual(coba_jadi_tanggal("2026-01-05"), date(2026, 1, 5))
        self.assertEqual(coba_jadi_tanggal(date(2026, 1, 5)), date(2026, 1, 5))

    def test_bukan_tanggal_dibiarkan(self):
        self.assertEqual(coba_jadi_tanggal("bukan tanggal"), "bukan tanggal")
        self.assertEqual(coba_jadi_tanggal(123), 123)


class TestRapikanWorkbook(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.masuk = Path(self.tmp.name) / "kotor.xlsx"
        _workbook_kotor(self.masuk)

    def tearDown(self):
        self.tmp.cleanup()

    def test_duplikat_dan_kosong_dihapus(self):
        keluar = Path(self.tmp.name) / "rapi.xlsx"
        laporan = rapikan_workbook(self.masuk, keluar)
        stat = laporan["sheet"]["Pelanggan"]
        # Awal 4 baris data (1 duplikat + 1 kosong), akhir harus 2 baris
        self.assertEqual(stat["baris_awal"], 4)
        self.assertEqual(stat["duplikat_dihapus"], 1)
        self.assertEqual(stat["baris_kosong_dihapus"], 1)
        self.assertEqual(stat["baris_akhir"], 2)

    def test_header_dan_tanggal_rapi_di_file_hasil(self):
        keluar = Path(self.tmp.name) / "rapi.xlsx"
        rapikan_workbook(self.masuk, keluar)
        wb = load_workbook(keluar)
        ws = wb["Pelanggan"]
        header = [c.value for c in ws[1]]
        self.assertEqual(header, ["nama_pelanggan", "no_hp", "tanggal_daftar"])
        # Baris pertama: spasi sudah rapi, tanggal jadi date
        # (openpyxl baca tanggal dari file sebagai datetime)
        self.assertEqual(ws["A2"].value, "Budi Santoso")
        nilai_tanggal = ws["C2"].value
        if hasattr(nilai_tanggal, "date"):
            nilai_tanggal = nilai_tanggal.date()
        self.assertEqual(nilai_tanggal, date(2026, 1, 5))
        self.assertEqual(ws["C2"].number_format, "YYYY-MM-DD")
        # Header tebal + freeze
        self.assertTrue(ws["A1"].font.bold)
        self.assertEqual(ws.freeze_panes, "A2")

    def test_sheet_ringkasan_dibuat(self):
        keluar = Path(self.tmp.name) / "rapi.xlsx"
        rapikan_workbook(self.masuk, keluar)
        wb = load_workbook(keluar)
        self.assertIn("Ringkasan", wb.sheetnames)
        ringkasan = wb["Ringkasan"]
        self.assertEqual(ringkasan["A1"].value, "sheet")
        self.assertEqual(ringkasan["A2"].value, "Pelanggan")
        self.assertEqual(ringkasan["E2"].value, 2)  # baris_akhir

    def test_file_bukan_xlsx_ditolak(self):
        with self.assertRaises(ValueError):
            rapikan_workbook(Path(self.tmp.name) / "data.csv")

    def test_file_tidak_ada_ditolak(self):
        with self.assertRaises(FileNotFoundError):
            rapikan_workbook(Path(self.tmp.name) / "nggak-ada.xlsx")


if __name__ == "__main__":
    unittest.main(verbosity=2)
