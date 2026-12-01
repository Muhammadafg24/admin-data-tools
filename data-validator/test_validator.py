#!/usr/bin/env python3
"""Tes cepat Data Validator.

Jalankan:  python3 test_validator.py
Harus keluar "SEMUA TES LULUS" kalau semua hitungan cocok
dengan sample-data-kotor.csv (12 baris, sengaja dibuat kotor).
"""

import csv

import config
from validator import (
    email_valid,
    hp_valid,
    normalisasi_hp,
    tanggal_valid,
    validasi_dataset,
)

gagal = []


def cek(nama, kondisi):
    status = "OK  " if kondisi else "GAGAL"
    print(f"[{status}] {nama}")
    if not kondisi:
        gagal.append(nama)


# --- unit: format email ---
cek("email valid diterima", email_valid("budi@gmail.com"))
cek("email tanpa @ ditolak", not email_valid("andi.wijaya@"))
cek("email tanpa TLD ditolak", not email_valid("rina@gmail"))

# --- unit: nomor HP Indonesia ---
cek("HP 08xx 12 digit diterima", hp_valid("081234567890"))
cek("HP +62 diterima", hp_valid("+6281234567890"))
cek("HP pakai dash diterima", hp_valid("0812-3456-7891"))
cek("HP terlalu pendek ditolak", not hp_valid("08123"))
cek("HP awalan bukan 08 ditolak", not hp_valid("071234567890"))

# --- unit: normalisasi HP ---
cek(
    "normalisasi 08xx -> +62",
    normalisasi_hp("0812-3456-7890") == "+6281234567890",
)

# --- unit: tanggal ---
cek("tanggal YYYY-MM-DD diterima", tanggal_valid("2026-01-05"))
cek("tanggal DD/MM/YYYY diterima", tanggal_valid("07/01/2026"))
cek("tanggal 32/13/2026 ditolak", not tanggal_valid("32/13/2026"))

# --- integrasi: sample-data-kotor.csv ---
with open("sample-data-kotor.csv", newline="", encoding="utf-8") as f:
    baris = list(csv.DictReader(f))

hasil = validasi_dataset(baris, config)
cek("total baris = 12", hasil["total"] == 12)
cek("baris valid = 5", len(hasil["valid"]) == 5)
cek("baris bermasalah = 7", len(hasil["invalid"]) == 7)
cek(
    "email salah ketemu 2",
    hasil["ringkasan_error"].get("email", 0) == 2,
)
cek(
    "nama kosong ketemu 1",
    hasil["ringkasan_error"].get("nama", 0) == 1,
)
cek(
    "duplikat ketemu 5",
    hasil["ringkasan_error"].get("duplikat", 0) == 5,
)
cek(
    "tanggal salah ketemu 1",
    hasil["ringkasan_error"].get("tanggal_daftar", 0) == 1,
)
cek(
    "HP baris valid dinormalisasi ke +62",
    all(v["no_hp"].startswith("+62") for v in hasil["valid"]),
)

print()
if gagal:
    print(f"{len(gagal)} TES GAGAL")
    raise SystemExit(1)
print("SEMUA TES LULUS")
