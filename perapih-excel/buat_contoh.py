#!/usr/bin/env python3
"""Bikin file contoh kotor (contoh-data-kotor.xlsx) buat nyoba Perapih Excel.

File ini sengaja kotor: header berantakan, spasi berlebih, ada baris
kosong, ada baris duplikat, format tanggal campur-campur.
Jalanin: python3 buat_contoh.py
"""

from datetime import date
from pathlib import Path

from openpyxl import Workbook

KELUAR = Path(__file__).resolve().parent / "contoh-data-kotor.xlsx"


def main() -> None:
    wb = Workbook()

    pelanggan = wb.active
    pelanggan.title = "Pelanggan"
    pelanggan.append([" Nama Pelanggan ", "No.HP", " Email ", "Tanggal Daftar"])
    pelanggan.append([" Budi Santoso ", "081234567890", "budi@mail.com", "05/01/2026"])
    pelanggan.append(["Siti  Aminah", "0812-3456-7891", " siti@mail.com ", "2026-01-06"])
    pelanggan.append(["Budi Santoso", "081234567890", "budi@mail.com", "05/01/2026"])  # duplikat
    pelanggan.append([None, None, None, None])  # baris kosong
    pelanggan.append([" Agus  Wijaya ", "081298765432", "agus@mail.com", "07-01-2026"])
    pelanggan.append(["Dewi Lestari", "081377788899", "dewi@mail.com", date(2026, 1, 8)])

    penjualan = wb.create_sheet("Penjualan")
    penjualan.append(["Kode Barang", " Nama Barang ", "Qty", " Harga ", "Tanggal Jual"])
    penjualan.append(["BRG-001", " Kopi  Gula Aren ", 10, 15000, "05/01/2026"])
    penjualan.append(["BRG-002", "Teh Melati", 5, 8000, "2026-01-06"])
    penjualan.append(["BRG-001", "Kopi Gula Aren", 10, 15000, "05/01/2026"])  # duplikat
    penjualan.append([None, None, None, None, None])  # baris kosong
    penjualan.append(["BRG-003", "Roti  Bakar Coklat", 8, 12000, "08-01-2026"])

    stok = wb.create_sheet("Stok")
    stok.append(["Nama Barang", " Stok Awal ", "Stok Akhir"])
    stok.append(["Kopi Gula Aren", 100, 90])
    stok.append(["Teh Melati", 50, 45])
    stok.append(["Teh Melati", 50, 45])  # duplikat
    stok.append(["Roti Bakar Coklat", 80, 72])

    wb.save(KELUAR)
    print(f"Contoh dibuat: {KELUAR}")


if __name__ == "__main__":
    main()
