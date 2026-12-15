#!/usr/bin/env python3
"""Tes Konverter Data. Jalanin: python3 test_converter.py"""
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from converter import (KonverterError, baca, baca_csv, baca_json, ratakan,
                       ringkasan, tebak_delimiter, tebak_tipe, tulis)

lolos = gagal = 0


def cek(nama, kondisi):
    global lolos, gagal
    if kondisi:
        lolos += 1
        print(f"  OK  {nama}")
    else:
        gagal += 1
        print(f"  GAGAL  {nama}")


with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)

    # Delimiter + baca CSV titik koma (gaya Excel Indonesia)
    cek("tebak delimiter titik koma", tebak_delimiter("a;b;c") == ";")
    cek("tebak delimiter koma", tebak_delimiter("a,b,c") == ",")
    contoh = Path(__file__).parent / "sample-data.csv"
    kolom, data = baca_csv(contoh)
    cek("CSV contoh 4 baris 6 kolom", len(data) == 4 and len(kolom) == 6)
    cek("nomor HP tetap string berawalan 0", data[0]["no_hp"] == "081234567890")

    # Tebak tipe
    cek("ribuan 1.500.000 jadi int", tebak_tipe("1.500.000") == 1500000)
    cek("int biasa", tebak_tipe("750000") == 750000)
    cek("float", tebak_tipe("12.5") == 12.5)
    cek("boolean", tebak_tipe("true") is True and tebak_tipe("false") is False)
    cek("kosong jadi None", tebak_tipe("") is None)
    cek("kode 001 tetap string", tebak_tipe("001") == "001")

    # CSV -> JSON dengan tipe
    keluar_json = tmp / "hasil.json"
    tulis(kolom, data, keluar_json)
    isi = json.loads(keluar_json.read_text())
    cek("JSON total_belanja jadi angka", isi[0]["total_belanja"] == 1500000)
    cek("JSON aktif jadi boolean", isi[2]["aktif"] is False)

    # JSON bersarang diratakan + balik ke CSV
    kolom_j, data_j = baca_json(Path(__file__).parent / "sample-data.json")
    cek("JSON bersarang jadi kategori.nama", "kategori.nama" in kolom_j)
    cek("ratakan list digabung", ratakan({"a": [1, 2]}) == {"a": "1; 2"})
    keluar_csv = tmp / "hasil.csv"
    tulis(kolom_j, data_j, keluar_csv)
    kolom2, data2 = baca_csv(keluar_csv)
    cek("JSON->CSV bolak-balik utuh",
        len(data2) == 3 and data2[0]["produk"] == "Kopi Robusta 1kg")

    # Excel bolak-balik
    keluar_xlsx = tmp / "hasil.xlsx"
    tulis(kolom, data, keluar_xlsx)
    kolom_x, data_x = baca(keluar_xlsx)
    cek("CSV->XLSX->baca lagi utuh",
        kolom_x == kolom and len(data_x) == 4 and data_x[0]["total_belanja"] == 1500000)

    # Markdown + SQL
    keluar_md = tmp / "tabel.md"
    tulis(kolom, data, keluar_md)
    teks_md = keluar_md.read_text()
    cek("Markdown ada header + pemisah", "| nama |" in teks_md and "| --- |" in teks_md)
    keluar_sql = tmp / "insert.sql"
    tulis(kolom, data, keluar_sql, tabel="pelanggan")
    teks_sql = keluar_sql.read_text()
    cek("SQL INSERT 4 baris", teks_sql.count("INSERT INTO pelanggan") == 4)
    cek("SQL angka tanpa kutip", "1500000" in teks_sql and "'1500000'" not in teks_sql)
    try:
        tulis(kolom, data, tmp / "x.sql", tabel="pelanggan; DROP TABLE x")
        cek("nama tabel jahat ditolak", False)
    except KonverterError:
        cek("nama tabel jahat ditolak", True)

    # Ringkasan + error handling
    info = {i["kolom"]: i for i in ringkasan(kolom, data)}
    cek("ringkasan tipe total_belanja int", info["total_belanja"]["tipe"] == "int")
    rusak = tmp / "rusak.csv"
    rusak.write_text("a,b\n1,2,3\n")
    try:
        baca_csv(rusak)
        cek("CSV kolom tidak sama ditolak", False)
    except KonverterError:
        cek("CSV kolom tidak sama ditolak", True)
    try:
        baca(tmp / "file.txt")
        cek("format tidak didukung ditolak", False)
    except KonverterError:
        cek("format tidak didukung ditolak", True)

print(f"\n{lolos} lolos, {gagal} gagal")
raise SystemExit(1 if gagal else 0)
