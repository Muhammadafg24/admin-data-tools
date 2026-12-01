"""Logika inti Data Validator.

Fungsi-fungsi di sini murni (tidak baca file, tidak print),
jadi gampang dites dan dipakai ulang dari script lain.
"""

import re
from collections import Counter, defaultdict
from datetime import datetime

EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
PHONE_RE = re.compile(r"^(\+62|62|0)8\d{7,11}$")


def bersihkan_teks(nilai):
    """Hapus spasi di ujung dan ganti spasi ganda jadi satu."""
    if nilai is None:
        return ""
    return re.sub(r"\s+", " ", str(nilai)).strip()


def normalisasi_hp(nomor):
    """Samakan format nomor HP: buang spasi/dash, 08xx -> +62 8xx."""
    if nomor is None:
        return ""
    angka = re.sub(r"[\s\-()]", "", str(nomor)).strip()
    if angka.startswith("08"):
        return "+62" + angka[1:]
    if angka.startswith("62") and not angka.startswith("+"):
        return "+" + angka
    return angka


def email_valid(email):
    """True kalau format email masuk akal (ada @, ada domain, ada TLD)."""
    return bool(EMAIL_RE.match(bersihkan_teks(email)))


def hp_valid(nomor):
    """True kalau nomor HP Indonesia valid: 08xx / +62 8xx, 10-13 digit."""
    angka = re.sub(r"[\s\-()]", "", str(nomor or "")).strip()
    if angka.startswith("+62"):
        digit = angka[3:]
    elif angka.startswith("62"):
        digit = angka[2:]
    elif angka.startswith("0"):
        digit = angka[1:]
    else:
        return False
    return digit.startswith("8") and 9 <= len(digit) <= 12 and digit.isdigit()


def tanggal_valid(teks):
    """True kalau tanggal bisa dibaca sebagai YYYY-MM-DD atau DD/MM/YYYY."""
    teks = bersihkan_teks(teks)
    for fmt in ("%Y-%m-%d", "%d/%m/%Y"):
        try:
            datetime.strptime(teks, fmt)
            return True
        except ValueError:
            continue
    return False


def validasi_baris(baris, config):
    """Cek satu baris data. Kembalikan list pesan error (kosong = valid).

    `baris` adalah dict {nama_kolom: nilai}.
    `config` adalah modul config.py (REQUIRED_FIELDS, dst).
    """
    error = []

    for kolom in config.REQUIRED_FIELDS:
        if not bersihkan_teks(baris.get(kolom, "")):
            error.append(f"{kolom}: wajib diisi")

    for kolom in config.EMAIL_FIELDS:
        nilai = bersihkan_teks(baris.get(kolom, ""))
        if nilai and not email_valid(nilai):
            error.append(f"{kolom}: format email salah ({nilai})")

    for kolom in config.PHONE_FIELDS:
        nilai = bersihkan_teks(baris.get(kolom, ""))
        if nilai and not hp_valid(nilai):
            error.append(f"{kolom}: format nomor HP salah ({nilai})")

    for kolom in config.DATE_FIELDS:
        nilai = bersihkan_teks(baris.get(kolom, ""))
        if nilai and not tanggal_valid(nilai):
            error.append(
                f"{kolom}: format tanggal salah ({nilai}), "
                "pakai YYYY-MM-DD atau DD/MM/YYYY"
            )

    return error


def cari_duplikat(baris_list, config):
    """Cari baris yang duplikat berdasarkan DUPLICATE_KEYS.

    Kembalikan dict {nomor_baris (1-based, di luar header): [pesan duplikat]}.
    Nomor baris mengikuti urutan di file CSV (baris data pertama = 2).
    """
    hasil = defaultdict(list)
    for kunci in config.DUPLICATE_KEYS:
        hitung = Counter()
        pertama_kali = {}
        for i, baris in enumerate(baris_list):
            nilai_kunci = tuple(
                bersihkan_teks(baris.get(k, "")).lower() for k in kunci
            )
            if all(v == "" for v in nilai_kunci):
                continue  # kosong semua -> bukan duplikat, tapi error wajib isi
            hitung[nilai_kunci] += 1
            pertama_kali.setdefault(nilai_kunci, i)
        for nilai_kunci, jumlah in hitung.items():
            if jumlah > 1:
                label = ", ".join(
                    f"{k}={v}" for k, v in zip(kunci, nilai_kunci)
                )
                for i, baris in enumerate(baris_list):
                    nilai = tuple(
                        bersihkan_teks(baris.get(k, "")).lower() for k in kunci
                    )
                    if nilai == nilai_kunci and i != pertama_kali[nilai_kunci]:
                        hasil[i + 2].append(
                            f"duplikat {label} (sama dengan baris "
                            f"{pertama_kali[nilai_kunci] + 2})"
                        )
    return dict(hasil)


def validasi_dataset(baris_list, config):
    """Validasi seluruh dataset.

    Kembalikan dict:
      - total: jumlah baris
      - valid: list baris yang lolos (sudah dibersihkan + HP dinormalisasi)
      - invalid: list {"baris": no_baris, "data": dict, "error": [pesan]}
      - ringkasan_error: {pesan_error: jumlah}
    """
    duplikat = cari_duplikat(baris_list, config)
    valid, invalid = [], []
    ringkasan = Counter()

    for i, baris in enumerate(baris_list):
        no_baris = i + 2
        bersih = {k: bersihkan_teks(v) for k, v in baris.items()}
        for kolom in config.PHONE_FIELDS:
            if bersih.get(kolom):
                bersih[kolom] = normalisasi_hp(bersih[kolom])
        error = validasi_baris(bersih, config)
        error += duplikat.get(no_baris, [])
        if error:
            invalid.append({"baris": no_baris, "data": bersih, "error": error})
            for pesan in error:
                # ringkas berdasarkan jenis error, bukan nilai spesifik
                if pesan.startswith("duplikat"):
                    jenis = "duplikat"
                else:
                    jenis = pesan.split(":")[0]
                ringkasan[jenis] += 1
        else:
            valid.append(bersih)

    return {
        "total": len(baris_list),
        "valid": valid,
        "invalid": invalid,
        "ringkasan_error": dict(ringkasan),
    }
