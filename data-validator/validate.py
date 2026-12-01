#!/usr/bin/env python3
"""Data Validator - CLI.

Cek file CSV data pelanggan: email/HP duplikat, format salah,
kolom wajib kosong, tanggal salah format. Hasilnya:
  1. File CSV berisi baris yang VALID saja (sudah dibersihkan).
  2. File CSV laporan error (nomor baris + daftar error).
  3. Ringkasan di terminal.

Tanpa install apa-apa, cuma Python 3 standar.

Cara pakai:
    python3 validate.py data-pelanggan.csv
    python3 validate.py data-pelanggan.csv -o hasil-bersih.csv -e laporan-error.csv
"""

import argparse
import csv
import sys

import config
from validator import validasi_dataset


def baca_csv(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        pembaca = csv.DictReader(f)
        if pembaca.fieldnames is None:
            return [], []
        return pembaca.fieldnames, list(pembaca)


def tulis_csv(path, fieldnames, baris_list):
    with open(path, "w", newline="", encoding="utf-8") as f:
        penulis = csv.DictWriter(f, fieldnames=fieldnames)
        penulis.writeheader()
        penulis.writerows(baris_list)


def main():
    parser = argparse.ArgumentParser(
        description="Validasi data pelanggan dari file CSV."
    )
    parser.add_argument("input", help="file CSV yang mau divalidasi")
    parser.add_argument(
        "-o", "--output", default="hasil-valid.csv",
        help="file CSV hasil (baris valid saja), default: hasil-valid.csv",
    )
    parser.add_argument(
        "-e", "--error", default="laporan-error.csv",
        help="file CSV laporan error, default: laporan-error.csv",
    )
    args = parser.parse_args()

    try:
        fieldnames, baris_list = baca_csv(args.input)
    except FileNotFoundError:
        print(f"File tidak ketemu: {args.input}", file=sys.stderr)
        return 1
    except Exception as exc:  # noqa: BLE001 - pesan ramah buat user awam
        print(f"Gagal baca file: {exc}", file=sys.stderr)
        return 1

    if not baris_list:
        print("File CSV kosong atau cuma ada header.")
        return 0

    hasil = validasi_dataset(baris_list, config)

    tulis_csv(args.output, fieldnames, hasil["valid"])
    tulis_csv(
        args.error,
        ["baris", "error"] + fieldnames,
        [
            {"baris": item["baris"], "error": "; ".join(item["error"]), **item["data"]}
            for item in hasil["invalid"]
        ],
    )

    total = hasil["total"]
    n_valid = len(hasil["valid"])
    n_invalid = len(hasil["invalid"])
    print(f"Total baris dicek : {total}")
    print(f"Valid            : {n_valid} ({n_valid / total * 100:.0f}%)")
    print(f"Bermasalah       : {n_invalid} ({n_invalid / total * 100:.0f}%)")
    print()
    print("Jenis error yang ketemu:")
    for jenis, jumlah in sorted(
        hasil["ringkasan_error"].items(), key=lambda x: -x[1]
    ):
        print(f"  - {jenis}: {jumlah} baris")
    print()
    print(f"Baris valid disimpan ke : {args.output}")
    print(f"Laporan error disimpan ke: {args.error}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
