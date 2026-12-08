"""CLI Kalkulator Lembur & Gaji.

Dua cara pakai:

1. Dari file JSON berisi daftar karyawan:
       python3 kalkulator-lembur-gaji/cli.py kalkulator-lembur-gaji/sample-data.json

2. Isi lewat tanya jawab di terminal (satu karyawan):
       python3 kalkulator-lembur-gaji/cli.py --interaktif

Opsi:
    -o HASIL.csv   ekspor rekap ke file CSV (mode file JSON saja)
    --tanpa-bpjs   matikan potongan BPJS untuk semua karyawan
    --tanpa-pph21  matikan estimasi PPh 21 untuk semua karyawan

Contoh file JSON ada di sample-data.json.
"""

import argparse
import csv
import json
import sys

from gaji import hitung_gaji, rekap_bulanan, rupiah


def _tanya(teks, default=0):
    jawaban = input(f"{teks} [{default}]: ").strip()
    if not jawaban:
        return default
    return float(jawaban.replace(".", "").replace(",", "."))


def _tanya_jam(teks):
    jawaban = input(f"{teks} (pisah koma, kosong = tidak ada): ").strip()
    if not jawaban:
        return []
    return [float(x.strip()) for x in jawaban.split(",") if x.strip()]


def mode_interaktif():
    print("=== Kalkulator Lembur & Gaji (1 karyawan) ===")
    nama = input("Nama karyawan: ").strip()
    karyawan = {
        "nama": nama,
        "gaji_pokok": _tanya("Gaji pokok bulanan"),
        "tunjangan": _tanya("Tunjangan bulanan"),
        "lembur_kerja": _tanya_jam("Jam lembur hari kerja per hari, misal 2,3"),
        "lembur_libur": _tanya_jam("Jam lembur hari libur per hari, misal 8"),
        "potongan_lain": _tanya("Potongan lain (pinjaman/dll)"),
    }
    hasil = hitung_gaji(karyawan)
    tampilkan_satu(hasil)


def tampilkan_satu(hasil):
    print()
    print(f"--- {hasil['nama']} ---")
    print(f"Gaji pokok        : {rupiah(hasil['gaji_pokok'])}")
    print(f"Tunjangan         : {rupiah(hasil['tunjangan'])}")
    print(f"Upah/jam          : {rupiah(hasil['upah_per_jam'])}")
    print(
        f"Lembur            : {hasil['jam_lembur_kerja']:g} jam kerja + "
        f"{hasil['jam_lembur_libur']:g} jam libur = {rupiah(hasil['total_lembur'])}"
    )
    print(f"Gaji bruto        : {rupiah(hasil['gaji_bruto'])}")
    print(f"  BPJS Kesehatan  : {rupiah(hasil['bpjs_kesehatan'])}")
    print(f"  JHT             : {rupiah(hasil['jht'])}")
    print(f"  Jaminan Pensiun : {rupiah(hasil['jp'])}")
    print(f"  PPh 21 (estimasi): {rupiah(hasil['pph21'])}")
    print(f"  Potongan lain   : {rupiah(hasil['potongan_lain'])}")
    print(f"Total potongan    : {rupiah(hasil['total_potongan'])}")
    print(f"GAJI BERSIH       : {rupiah(hasil['gaji_bersih'])}")


def ekspor_csv(hasil, total, path):
    kolom = [
        "nama", "gaji_pokok", "tunjangan", "jam_lembur_kerja",
        "jam_lembur_libur", "total_lembur", "gaji_bruto",
        "bpjs_kesehatan", "jht", "jp", "pph21", "potongan_lain",
        "total_potongan", "gaji_bersih",
    ]
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=kolom, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(hasil)
        writer.writerow({
            "nama": "TOTAL",
            "gaji_pokok": total["total_gaji_pokok"],
            "total_lembur": total["total_lembur"],
            "gaji_bruto": total["total_bruto"],
            "total_potongan": total["total_potongan"],
            "gaji_bersih": total["total_bersih"],
        })
    print(f"\nRekap tersimpan di: {path}")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Kalkulator Lembur & Gaji")
    parser.add_argument("file", nargs="?", help="File JSON daftar karyawan")
    parser.add_argument("--interaktif", action="store_true",
                        help="Isi satu karyawan lewat tanya jawab")
    parser.add_argument("-o", "--output", help="Ekspor rekap ke file CSV")
    parser.add_argument("--tanpa-bpjs", action="store_true")
    parser.add_argument("--tanpa-pph21", action="store_true")
    args = parser.parse_args(argv)

    if args.interaktif:
        mode_interaktif()
        return 0
    if not args.file:
        parser.print_help()
        return 2

    with open(args.file, encoding="utf-8") as f:
        data = json.load(f)
    daftar = data if isinstance(data, list) else data.get("karyawan", [])
    for karyawan in daftar:
        if args.tanpa_bpjs:
            karyawan["tanpa_bpjs"] = True
        if args.tanpa_pph21:
            karyawan["tanpa_pph21"] = True

    hasil, total = rekap_bulanan(daftar)
    for satu in hasil:
        tampilkan_satu(satu)

    print()
    print("=== REKAP BULANAN ===")
    print(f"Karyawan dihitung  : {total['jumlah_karyawan']}")
    print(f"Total gaji pokok  : {rupiah(total['total_gaji_pokok'])}")
    print(f"Total lembur      : {rupiah(total['total_lembur'])}")
    print(f"Total bruto       : {rupiah(total['total_bruto'])}")
    print(f"Total potongan    : {rupiah(total['total_potongan'])}")
    print(f"TOTAL DIBAYARKAN  : {rupiah(total['total_bersih'])}")
    for err in total["error"]:
        print(f"ERROR: {err['nama']} — {err['error']}")

    if args.output:
        ekspor_csv(hasil, total, args.output)
    return 0


if __name__ == "__main__":
    sys.exit(main())
