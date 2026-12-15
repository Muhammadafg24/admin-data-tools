#!/usr/bin/env python3
"""CLI Konverter Data.

Contoh:
  python3 cli.py convert sample-data.csv hasil.json
  python3 cli.py convert sample-data.json hasil.xlsx
  python3 cli.py convert sample-data.csv tabel.md
  python3 cli.py convert sample-data.csv insert.sql --tabel pelanggan
  python3 cli.py info sample-data.csv
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from converter import KonverterError, baca, ringkasan, tulis


def perintah_convert(args):
    kolom, data = baca(args.input, sheet=args.sheet)
    tulis(kolom, data, args.output, infer=not args.tanpa_tebak_tipe,
          tabel=args.tabel)
    print(f"Beres: {args.input} -> {args.output} "
          f"({len(data)} baris, {len(kolom)} kolom: {', '.join(kolom)})")
    return 0


def perintah_info(args):
    kolom, data = baca(args.input, sheet=args.sheet)
    print(f"File: {args.input}")
    print(f"Baris: {len(data)} | Kolom: {len(kolom)}")
    print("\nKolom:")
    for info in ringkasan(kolom, data):
        print(f"  - {info['kolom']}: tipe {info['tipe']}, kosong {info['kosong']}")
    print("\nContoh 3 baris pertama:")
    for baris in data[:3]:
        print("  " + " | ".join(f"{k}={baris.get(k, '')}" for k in kolom))
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description="Konverter CSV/JSON/Excel/Markdown/SQL")
    sub = parser.add_subparsers(dest="perintah", required=True)

    p_convert = sub.add_parser("convert", help="Ubah format file")
    p_convert.add_argument("input")
    p_convert.add_argument("output")
    p_convert.add_argument("--sheet", help="Nama sheet Excel yang dibaca")
    p_convert.add_argument("--tabel", default="data", help="Nama tabel buat output SQL")
    p_convert.add_argument("--tanpa-tebak-tipe", action="store_true",
                           help="Semua nilai tetap string (angka tidak diubah)")
    p_convert.set_defaults(fungsi=perintah_convert)

    p_info = sub.add_parser("info", help="Lihat ringkasan isi file")
    p_info.add_argument("input")
    p_info.add_argument("--sheet", help="Nama sheet Excel yang dibaca")
    p_info.set_defaults(fungsi=perintah_info)

    args = parser.parse_args(argv)
    for berkas in (args.input,):
        if not Path(berkas).exists():
            print(f"File tidak ketemu: {berkas}", file=sys.stderr)
            return 1
    try:
        return args.fungsi(args)
    except KonverterError as e:
        print(f"Gagal: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
