#!/usr/bin/env python3
"""CLI Rekap Penjualan.

Contoh:
  python3 cli.py sample-penjualan.csv
  python3 cli.py data.csv --md laporan.md --csv rekap-kategori.csv --top 10
"""
import argparse
import sys
from pathlib import Path

from penjualan import baca_csv, format_rupiah, laporan_markdown, rekap_kategori_csv, ringkas


def main(argv=None):
    p = argparse.ArgumentParser(description="Rekap penjualan dari CSV")
    p.add_argument("input", help="file CSV penjualan")
    p.add_argument("--md", help="tulis laporan Markdown ke file ini")
    p.add_argument("--csv", help="tulis rekap per kategori (CSV) ke file ini")
    p.add_argument("--top", type=int, default=5, help="jumlah produk teratas (default 5)")
    args = p.parse_args(argv)

    path = Path(args.input)
    if not path.exists():
        print(f"File tidak ketemu: {path}", file=sys.stderr)
        return 1
    transaksi, errors = baca_csv(path.read_text(encoding="utf-8-sig"))
    if not transaksi:
        print("Tidak ada transaksi valid.", file=sys.stderr)
        for e in errors:
            print(f"  baris {e['baris']}: {e['error']}", file=sys.stderr)
        return 1

    r = ringkas(transaksi)
    print(f"Periode          : {r['periode'][0]} s/d {r['periode'][1]}")
    print(f"Transaksi valid  : {r['total_transaksi']}  (bermasalah: {len(errors)})")
    print(f"Total qty        : {r['total_qty']}")
    print(f"Omzet            : {format_rupiah(r['omzet'])}")
    print(f"Rata-rata/trx    : {format_rupiah(r['rata_rata_transaksi'])}")
    print(f"Terlaris (omzet) : {r['produk_terlaris_omzet']}")
    print(f"Terlaris (qty)   : {r['produk_terlaris_qty']}")
    print("\nPer kategori:")
    for nama, d in r["per_kategori"].items():
        print(f"  {nama:<20} {d['transaksi']:>3} trx  qty {d['qty']:>4}  {format_rupiah(d['omzet'])}")
    print(f"\n{args.top} produk teratas:")
    for nama, d in list(r["per_produk"].items())[:args.top]:
        print(f"  {nama:<30} qty {d['qty']:>4}  {format_rupiah(d['omzet'])}")
    if errors:
        print("\nBaris bermasalah (tidak ikut dihitung):")
        for e in errors:
            print(f"  baris {e['baris']}: {e['error']}")
    if args.md:
        Path(args.md).write_text(laporan_markdown(r, errors, args.top), encoding="utf-8")
        print(f"\nLaporan Markdown ditulis ke {args.md}")
    if args.csv:
        Path(args.csv).write_text(rekap_kategori_csv(r), encoding="utf-8")
        print(f"Rekap kategori CSV ditulis ke {args.csv}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
