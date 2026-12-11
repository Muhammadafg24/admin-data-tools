#!/usr/bin/env python3
"""CLI Perapih Excel: rapikan file .xlsx multi-sheet jadi rapi.

Cara pakai:
    python3 rapikan.py contoh-data-kotor.xlsx
    python3 rapikan.py data.xlsx -o data-rapi.xlsx
    python3 rapikan.py data.xlsx --cetak-laporan

Hasil: file baru (default: nama sama + "-rapi.xlsx") + sheet "Ringkasan"
di dalamnya yang isinya jumlah baris sebelum/sesudah per sheet.
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from excel_tidy import rapikan_workbook  # noqa: E402


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Rapikan file Excel multi-sheet: header, spasi, "
                    "baris kosong, duplikat, format tanggal.")
    parser.add_argument("file", help="File .xlsx yang mau dirapikan")
    parser.add_argument("-o", "--output", default=None,
                        help="Nama file hasil (default: <nama>-rapi.xlsx)")
    parser.add_argument("--cetak-laporan", action="store_true",
                        help="Cetak ringkasan per sheet ke terminal")
    args = parser.parse_args(argv)

    try:
        laporan = rapikan_workbook(args.file, args.output)
    except FileNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1

    print(f"Hasil disimpan: {laporan['file_keluar']}")
    for nama, stat in laporan["sheet"].items():
        print(f"  {nama}: {stat['baris_awal']} baris -> {stat['baris_akhir']} baris "
              f"(kosong dihapus: {stat['baris_kosong_dihapus']}, "
              f"duplikat dihapus: {stat['duplikat_dihapus']})")
    if args.cetak_laporan:
        print("\nDetail lengkap ada di sheet 'Ringkasan' di file hasil.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
