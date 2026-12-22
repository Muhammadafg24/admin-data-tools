"""Logika inti rekap absensi karyawan.

Saya pisah logikanya dari CLI biar gampang dites dan dipakai ulang.
Semua hitungan pakai menit, baru diubah ke jam pas ditampilkan.
"""
from __future__ import annotations

import csv
import io
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import date, time

STATUS_VALID = {"hadir", "izin", "sakit", "cuti", "alfa"}
KOLOM_WAJIB = ("nama", "tanggal", "status")


@dataclass
class Aturan:
    jam_masuk: time = time(8, 0)
    jam_pulang: time = time(17, 0)
    toleransi_menit: int = 15
    istirahat_menit: int = 60

    def __post_init__(self):
        if self.jam_pulang <= self.jam_masuk:
            raise ValueError("jam pulang harus setelah jam masuk")
        if self.toleransi_menit < 0 or self.istirahat_menit < 0:
            raise ValueError("toleransi dan istirahat tidak boleh negatif")


@dataclass
class BarisAbsensi:
    nama: str
    tanggal: date
    status: str
    jam_masuk: time | None = None
    jam_pulang: time | None = None
    telat_menit: int = 0
    pulang_cepat_menit: int = 0
    lembur_menit: int = 0
    kerja_menit: int = 0


@dataclass
class HasilRekap:
    baris: list[BarisAbsensi] = field(default_factory=list)
    error: list[dict] = field(default_factory=list)
    ringkasan: list[dict] = field(default_factory=list)


def parse_jam(teks: str) -> time:
    """Terima '08:05' atau '8.05' (khas ketikan Indonesia)."""
    teks = teks.strip().replace(".", ":")
    bagian = teks.split(":")
    if len(bagian) != 2:
        raise ValueError(f"format jam salah: {teks!r}, contoh yang benar 08:05")
    jam, menit = int(bagian[0]), int(bagian[1])
    if not (0 <= jam <= 23 and 0 <= menit <= 59):
        raise ValueError(f"jam di luar rentang: {teks!r}")
    return time(jam, menit)


def parse_tanggal(teks: str) -> date:
    """Terima YYYY-MM-DD atau DD/MM/YYYY."""
    teks = teks.strip()
    for pemisah, urutan in (("-", "ymd"), ("/", "dmy")):
        bagian = teks.split(pemisah)
        if len(bagian) == 3:
            try:
                angka = [int(x) for x in bagian]
            except ValueError:
                break
            try:
                if urutan == "ymd":
                    return date(angka[0], angka[1], angka[2])
                return date(angka[2], angka[1], angka[0])
            except ValueError:
                raise ValueError(f"tanggal tidak masuk akal: {teks!r}") from None
    raise ValueError(f"format tanggal salah: {teks!r}, pakai YYYY-MM-DD atau DD/MM/YYYY")


def _menit(jam: time) -> int:
    return jam.hour * 60 + jam.minute


def hitung_baris(baris: BarisAbsensi, aturan: Aturan) -> BarisAbsensi:
    if baris.status != "hadir" or baris.jam_masuk is None or baris.jam_pulang is None:
        return baris
    masuk, pulang = _menit(baris.jam_masuk), _menit(baris.jam_pulang)
    standar_masuk, standar_pulang = _menit(aturan.jam_masuk), _menit(aturan.jam_pulang)
    telat = masuk - standar_masuk
    baris.telat_menit = telat if telat > aturan.toleransi_menit else 0
    baris.pulang_cepat_menit = max(0, standar_pulang - pulang)
    baris.lembur_menit = max(0, pulang - standar_pulang)
    baris.kerja_menit = max(0, pulang - masuk - aturan.istirahat_menit)
    return baris


def baca_csv(teks: str, aturan: Aturan | None = None) -> HasilRekap:
    aturan = aturan or Aturan()
    # Excel Indonesia sering pakai titik koma; tebak dari baris header.
    baris_pertama = teks.splitlines()[0] if teks.splitlines() else ""
    pemisah = ";" if baris_pertama.count(";") > baris_pertama.count(",") else ","
    pembaca = csv.DictReader(io.StringIO(teks), delimiter=pemisah)
    if not pembaca.fieldnames:
        raise ValueError("file kosong, tidak ada header")
    header = {(h or "").strip().lower(): h for h in pembaca.fieldnames}
    kurang = [k for k in KOLOM_WAJIB if k not in header]
    if kurang:
        raise ValueError(f"kolom wajib tidak ada: {', '.join(kurang)}")

    hasil = HasilRekap()
    terlihat: set[tuple[str, date]] = set()
    for nomor, mentah in enumerate(pembaca, start=2):
        data = {k: (mentah.get(header[k]) or "").strip() if k in header else ""
                for k in ("nama", "tanggal", "status", "jam_masuk", "jam_pulang")}
        if not any(data.values()):
            continue
        masalah = []
        nama = " ".join(data["nama"].split())
        if not nama:
            masalah.append("nama kosong")
        status = data["status"].lower()
        if status not in STATUS_VALID:
            masalah.append(f"status tidak dikenal: {data['status']!r} "
                            f"(pilih: {', '.join(sorted(STATUS_VALID))})")
        tanggal = None
        try:
            tanggal = parse_tanggal(data["tanggal"])
        except ValueError as e:
            masalah.append(str(e))
        jam_masuk = jam_pulang = None
        if status == "hadir":
            for kunci in ("jam_masuk", "jam_pulang"):
                if not data[kunci]:
                    masalah.append(f"{kunci} kosong padahal status hadir")
                else:
                    try:
                        nilai = parse_jam(data[kunci])
                    except ValueError as e:
                        masalah.append(str(e))
                    else:
                        if kunci == "jam_masuk":
                            jam_masuk = nilai
                        else:
                            jam_pulang = nilai
            if jam_masuk and jam_pulang and jam_pulang <= jam_masuk:
                masalah.append("jam pulang harus setelah jam masuk")
        if nama and tanggal and (nama.lower(), tanggal) in terlihat:
            masalah.append("duplikat: nama + tanggal yang sama sudah ada")
        if masalah:
            hasil.error.append({"baris": nomor, "nama": nama, "tanggal": data["tanggal"],
                                "error": "; ".join(masalah)})
            continue
        terlihat.add((nama.lower(), tanggal))
        hasil.baris.append(hitung_baris(
            BarisAbsensi(nama, tanggal, status, jam_masuk, jam_pulang), aturan))

    hasil.ringkasan = buat_ringkasan(hasil.baris)
    return hasil


def buat_ringkasan(baris: list[BarisAbsensi]) -> list[dict]:
    per_orang: dict[str, dict] = {}
    for b in baris:
        r = per_orang.setdefault(b.nama, {
            "nama": b.nama, "hadir": 0, "izin": 0, "sakit": 0, "cuti": 0, "alfa": 0,
            "hari_telat": 0, "total_telat_menit": 0, "total_pulang_cepat_menit": 0,
            "total_lembur_menit": 0, "total_kerja_menit": 0, "_masuk": [],
        })
        r[b.status] += 1
        if b.status == "hadir":
            r["total_telat_menit"] += b.telat_menit
            r["hari_telat"] += 1 if b.telat_menit else 0
            r["total_pulang_cepat_menit"] += b.pulang_cepat_menit
            r["total_lembur_menit"] += b.lembur_menit
            r["total_kerja_menit"] += b.kerja_menit
            r["_masuk"].append(_menit(b.jam_masuk))
    ringkasan = []
    for nama in sorted(per_orang):
        r = per_orang[nama]
        masuk = r.pop("_masuk")
        rata = round(sum(masuk) / len(masuk)) if masuk else None
        r["rata_rata_masuk"] = f"{rata // 60:02d}:{rata % 60:02d}" if rata is not None else "-"
        r["total_kerja_jam"] = round(r["total_kerja_menit"] / 60, 2)
        r["total_lembur_jam"] = round(r["total_lembur_menit"] / 60, 2)
        ringkasan.append(r)
    return ringkasan


KOLOM_REKAP = ["nama", "hadir", "izin", "sakit", "cuti", "alfa", "hari_telat",
               "total_telat_menit", "total_pulang_cepat_menit", "total_lembur_menit",
               "total_lembur_jam", "total_kerja_menit", "total_kerja_jam", "rata_rata_masuk"]


def ringkasan_ke_csv(ringkasan: list[dict]) -> str:
    keluaran = io.StringIO()
    penulis = csv.DictWriter(keluaran, fieldnames=KOLOM_REKAP, extrasaction="ignore")
    penulis.writeheader()
    penulis.writerows(ringkasan)
    return keluaran.getvalue()


def error_ke_csv(error: list[dict]) -> str:
    keluaran = io.StringIO()
    penulis = csv.DictWriter(keluaran, fieldnames=["baris", "nama", "tanggal", "error"])
    penulis.writeheader()
    penulis.writerows(error)
    return keluaran.getvalue()
