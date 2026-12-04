#!/usr/bin/env python3
"""CLI Invoice Generator.

Dua cara pakai:

1. Dari file JSON (lihat sample-data.json buat contoh formatnya):
       python3 cli.py sample-data.json

2. Interaktif (jawab pertanyaan satu-satu):
       python3 cli.py --interaktif

Hasilnya: ringkasan di terminal + file invoice.html (siap print/PDF)
dan invoice.json di folder yang sama dengan file input, atau di
folder kerja kalau pakai mode interaktif.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from export import ekspor_html, ekspor_json
from invoice import Invoice, InvoiceError


def muat_dari_json(path: Path) -> Invoice:
    """Baca data invoice dari file JSON dan bangun objek Invoice."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise InvoiceError(f"File {path} bukan JSON yang valid: {e}") from e

    if not isinstance(data, dict):
        raise InvoiceError("Isi JSON harus berupa satu objek invoice.")

    items = data.get("items")
    if not isinstance(items, list) or not items:
        raise InvoiceError("Invoice harus punya minimal 1 item di 'items'.")

    invoice = Invoice(
        nomor=data.get("nomor", ""),
        penjual=data.get("penjual", ""),
        pembeli=data.get("pembeli", ""),
        tanggal=data.get("tanggal", ""),
        jatuh_tempo=data.get("jatuh_tempo", ""),
        diskon_persen=data.get("diskon_persen", 0),
        pakai_ppn=data.get("pakai_ppn", True),
        catatan=data.get("catatan", ""),
    )
    for item in items:
        if not isinstance(item, dict):
            raise InvoiceError("Setiap item harus berupa objek JSON.")
        invoice.tambah_item(
            item.get("deskripsi", ""),
            item.get("jumlah", 0),
            item.get("harga_satuan", 0),
        )
    return invoice


def tanya(teks: str, wajib: bool = True) -> str:
    """Tanya satu input ke user, ulangi kalau wajib tapi kosong."""
    while True:
        jawaban = input(teks).strip()
        if jawaban or not wajib:
            return jawaban
        print("  (tidak boleh kosong, coba lagi)")


def tanya_angka(teks: str, default: int = 0) -> int:
    """Tanya angka bulat, ulangi kalau bukan angka."""
    while True:
        jawaban = input(teks).strip()
        if not jawaban:
            return default
        try:
            nilai = int(jawaban.replace(".", "").replace(",", ""))
        except ValueError:
            print("  (harus angka, coba lagi)")
            continue
        if nilai < 0:
            print("  (tidak boleh negatif, coba lagi)")
            continue
        return nilai


def mode_interaktif() -> Invoice:
    """Bangun invoice dengan tanya jawab di terminal."""
    print("=== Buat Invoice Baru ===")
    invoice = Invoice(
        nomor=tanya("Nomor invoice (cth: INV-2026-0001): "),
        penjual=tanya("Nama penjual / usahamu: "),
        pembeli=tanya("Nama pembeli / klien: "),
        tanggal=tanya("Tanggal (YYYY-MM-DD, kosong = hari ini): ", wajib=False)
        or __import__("datetime").date.today().isoformat(),
        jatuh_tempo=tanya("Jatuh tempo (YYYY-MM-DD, kosong = tanpa): ", wajib=False),
        diskon_persen=float(
            tanya("Diskon persen (kosong = 0): ", wajib=False) or 0
        ),
        pakai_ppn=tanya("Pakai PPN 11%? (y/n, default y): ", wajib=False).lower()
        != "n",
        catatan=tanya("Catatan (kosong = tanpa): ", wajib=False),
    )
    print("\n--- Item (ketik deskripsi kosong untuk selesai) ---")
    while True:
        deskripsi = input("Deskripsi item: ").strip()
        if not deskripsi:
            break
        jumlah = tanya_angka("  Jumlah: ", default=1) or 1
        harga = tanya_angka("  Harga satuan (Rp): ")
        invoice.tambah_item(deskripsi, jumlah, harga)
    if not invoice.items:
        raise InvoiceError("Invoice batal: belum ada item yang dimasukkan.")
    return invoice


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Bikin invoice lengkap (item, diskon, PPN, ekspor HTML/JSON).")
    parser.add_argument("file_json", nargs="?", help="File JSON berisi data invoice (lihat sample-data.json).")
    parser.add_argument("--interaktif", "-i", action="store_true", help="Isi invoice lewat tanya jawab di terminal.")
    parser.add_argument("--tanpa-ppn", action="store_true", help="Jangan hitung PPN 11%.")
    parser.add_argument("--keluaran", "-o", default="", help="Folder keluaran (default: folder file input / folder kerja).")
    args = parser.parse_args(argv)

    try:
        if args.interaktif:
            invoice = mode_interaktif()
            folder = Path(args.keluaran) if args.keluaran else Path.cwd()
        elif args.file_json:
            sumber = Path(args.file_json)
            if not sumber.exists():
                print(f"File tidak ditemukan: {sumber}", file=sys.stderr)
                return 1
            invoice = muat_dari_json(sumber)
            folder = Path(args.keluaran) if args.keluaran else sumber.parent
        else:
            parser.print_help()
            return 1

        if args.tanpa_ppn:
            invoice.pakai_ppn = False

        folder.mkdir(parents=True, exist_ok=True)
        nama_dasar = invoice.nomor.replace("/", "-")
        html_path = ekspor_html(invoice, folder / f"invoice-{nama_dasar}.html")
        json_path = ekspor_json(invoice, folder / f"invoice-{nama_dasar}.json")

        print()
        print(invoice.ringkasan())
        print()
        print(f"HTML tersimpan : {html_path}")
        print(f"JSON tersimpan : {json_path}")
        print("Buka file HTML di browser untuk print / simpan jadi PDF.")
        return 0
    except InvoiceError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
