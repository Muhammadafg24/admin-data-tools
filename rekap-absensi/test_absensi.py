#!/usr/bin/env python3
"""Tes rekap absensi. Jalankan: python3 test_absensi.py"""
import sys
from datetime import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from absensi import Aturan, baca_csv, parse_jam, parse_tanggal, ringkasan_ke_csv

lulus = 0


def cek(nama, kondisi):
    global lulus
    assert kondisi, f"GAGAL: {nama}"
    lulus += 1
    print(f"  ok - {nama}")


cek("parse jam titik", parse_jam("8.05") == time(8, 5))
cek("parse tanggal dmy", str(parse_tanggal("01/12/2026")) == "2026-12-01")
cek("parse tanggal ymd", str(parse_tanggal("2026-12-01")) == "2026-12-01")

contoh = (Path(__file__).parent / "sample-absensi.csv").read_text(encoding="utf-8")
hasil = baca_csv(contoh)
cek("baris valid 10 dari 14", len(hasil.baris) == 10)
cek("4 baris error (duplikat, pulang<masuk, tanggal 32, jam kosong)", len(hasil.error) == 4)

per = {r["nama"]: r for r in hasil.ringkasan}
budi = per["Budi Santoso"]
cek("Budi hadir 3 sakit 1", budi["hadir"] == 3 and budi["sakit"] == 1)
cek("Budi telat cuma 30m (08:10 masih toleransi)", budi["total_telat_menit"] == 30)
cek("Budi lembur 70m (10+60)", budi["total_lembur_menit"] == 70)
cek("Budi kerja 495+450+530=1475m", budi["total_kerja_menit"] == 1475)
sari = per["Sari Wulandari"]
cek("Sari pulang cepat 30m", sari["total_pulang_cepat_menit"] == 30)
cek("Sari lembur 47m (45+2)", sari["total_lembur_menit"] == 47)
cek("Andi alfa 1, telat 60m", per["Andi Pratama"]["alfa"] == 1
    and per["Andi Pratama"]["total_telat_menit"] == 60)
cek("Dewi & Rina tidak masuk ringkasan", "Dewi Lestari" not in per and "Rina Amelia" not in per)
cek("rata-rata masuk Budi 08:12", budi["rata_rata_masuk"] == "08:12")

titik_koma = "nama;tanggal;status;jam_masuk;jam_pulang\nTes;2026-12-01;hadir;08:00;17:00\n"
cek("CSV titik koma terbaca", len(baca_csv(titik_koma).baris) == 1)

ketat = baca_csv(contoh, Aturan(toleransi_menit=0))
cek("toleransi 0: Budi telat 40m", {r["nama"]: r for r in ketat.ringkasan}
    ["Budi Santoso"]["total_telat_menit"] == 40)

try:
    baca_csv("nama,tanggal\nTes,2026-12-01\n")
    cek("kolom kurang harus error", False)
except ValueError:
    cek("kolom kurang harus error", True)

csv_hasil = ringkasan_ke_csv(hasil.ringkasan)
cek("ekspor CSV ada header + Budi", csv_hasil.startswith("nama,hadir") and "Budi Santoso" in csv_hasil)

print(f"\nSemua {lulus} tes lulus.")
