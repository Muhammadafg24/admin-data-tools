"""Logika inti Rekap Penjualan.

Saya pisahkan dari CLI supaya hitungannya bisa dites sendiri
tanpa harus jalanin terminal.
"""
import csv
import io
from collections import defaultdict
from datetime import datetime

KOLOM_WAJIB = ["tanggal", "produk", "kategori", "qty", "harga_satuan"]


def format_rupiah(nilai):
    return "Rp" + f"{round(nilai):,}".replace(",", ".")


def parse_tanggal(teks):
    teks = (teks or "").strip()
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y"):
        try:
            return datetime.strptime(teks, fmt).date()
        except ValueError:
            continue
    return None


def parse_angka(teks):
    """Terima 1500000, 1.500.000, 1500000,50, Rp1.500.000."""
    if teks is None:
        return None
    s = str(teks).strip().replace("Rp", "").replace(" ", "")
    if not s:
        return None
    if "," in s and "." in s:          # 1.500.000,50
        s = s.replace(".", "").replace(",", ".")
    elif "," in s:                       # 1500,50 atau 1,500
        bagian = s.split(",")
        s = s.replace(",", ".") if len(bagian[-1]) != 3 else s.replace(",", "")
    elif s.count(".") >= 1 and all(len(p) == 3 for p in s.split(".")[1:]):
        s = s.replace(".", "")          # 1.500.000
    try:
        return float(s)
    except ValueError:
        return None


def baca_csv(teks):
    """Balikin (transaksi_valid, daftar_error).

    Baris bermasalah nggak saya buang diam-diam: masuk daftar error
    lengkap sama nomor barisnya, biar bisa dibenerin di sumbernya.
    """
    # Excel Indonesia sering pakai titik koma
    baris_pertama = teks.splitlines()[0] if teks.splitlines() else ""
    pemisah = ";" if baris_pertama.count(";") > baris_pertama.count(",") else ","
    reader = csv.DictReader(io.StringIO(teks), delimiter=pemisah)
    if not reader.fieldnames:
        return [], [{"baris": 1, "error": "file kosong / header tidak ada"}]
    header = [(h or "").strip().lower().replace(" ", "_") for h in reader.fieldnames]
    hilang = [k for k in KOLOM_WAJIB if k not in header]
    if hilang:
        return [], [{"baris": 1, "error": "kolom wajib tidak ada: " + ", ".join(hilang)}]

    transaksi, errors = [], []
    for nomor, mentah in enumerate(reader, start=2):
        row = {(k or "").strip().lower().replace(" ", "_"): (v or "").strip()
               for k, v in mentah.items() if k}
        if not any(row.values()):
            continue
        masalah = []
        tanggal = parse_tanggal(row.get("tanggal"))
        if tanggal is None:
            masalah.append(f"tanggal tidak valid: {row.get('tanggal')!r}")
        produk = row.get("produk", "")
        kategori = row.get("kategori", "")
        if not produk:
            masalah.append("produk kosong")
        if not kategori:
            masalah.append("kategori kosong")
        qty = parse_angka(row.get("qty"))
        if qty is None or qty <= 0 or qty != int(qty):
            masalah.append(f"qty harus bilangan bulat > 0: {row.get('qty')!r}")
        harga = parse_angka(row.get("harga_satuan"))
        if harga is None or harga < 0:
            masalah.append(f"harga_satuan tidak valid: {row.get('harga_satuan')!r}")
        diskon = parse_angka(row.get("diskon_persen")) if row.get("diskon_persen") else 0.0
        if diskon is None or not 0 <= diskon <= 100:
            masalah.append(f"diskon_persen harus 0-100: {row.get('diskon_persen')!r}")
        if masalah:
            errors.append({"baris": nomor, "error": "; ".join(masalah)})
            continue
        subtotal = qty * harga * (1 - diskon / 100)
        transaksi.append({
            "tanggal": tanggal, "produk": produk, "kategori": kategori,
            "qty": int(qty), "harga_satuan": harga,
            "diskon_persen": diskon, "subtotal": subtotal,
        })
    return transaksi, errors


def ringkas(transaksi):
    per_kategori = defaultdict(lambda: {"transaksi": 0, "qty": 0, "omzet": 0.0})
    per_produk = defaultdict(lambda: {"transaksi": 0, "qty": 0, "omzet": 0.0})
    per_bulan = defaultdict(lambda: {"transaksi": 0, "qty": 0, "omzet": 0.0})
    for t in transaksi:
        for wadah, kunci in ((per_kategori, t["kategori"]),
                             (per_produk, t["produk"]),
                             (per_bulan, t["tanggal"].strftime("%Y-%m"))):
            wadah[kunci]["transaksi"] += 1
            wadah[kunci]["qty"] += t["qty"]
            wadah[kunci]["omzet"] += t["subtotal"]
    omzet = sum(t["subtotal"] for t in transaksi)
    urut_produk = sorted(per_produk.items(), key=lambda x: (-x[1]["omzet"], x[0]))
    return {
        "total_transaksi": len(transaksi),
        "total_qty": sum(t["qty"] for t in transaksi),
        "omzet": omzet,
        "rata_rata_transaksi": omzet / len(transaksi) if transaksi else 0.0,
        "per_kategori": dict(sorted(per_kategori.items(), key=lambda x: -x[1]["omzet"])),
        "per_produk": dict(urut_produk),
        "per_bulan": dict(sorted(per_bulan.items())),
        "produk_terlaris_omzet": urut_produk[0][0] if urut_produk else None,
        "produk_terlaris_qty": (max(per_produk, key=lambda p: per_produk[p]["qty"])
                                if per_produk else None),
        "periode": (min(t["tanggal"] for t in transaksi),
                    max(t["tanggal"] for t in transaksi)) if transaksi else None,
    }


def laporan_markdown(r, errors, top=5):
    baris = ["# Laporan Rekap Penjualan", ""]
    if r["periode"]:
        baris.append(f"Periode: {r['periode'][0]} s/d {r['periode'][1]}")
    baris += [
        f"Total transaksi valid: {r['total_transaksi']}",
        f"Total qty terjual: {r['total_qty']}",
        f"Omzet (setelah diskon): {format_rupiah(r['omzet'])}",
        f"Rata-rata per transaksi: {format_rupiah(r['rata_rata_transaksi'])}",
        "", "## Per Kategori", "",
        "| Kategori | Transaksi | Qty | Omzet |", "|---|---:|---:|---:|",
    ]
    for nama, d in r["per_kategori"].items():
        baris.append(f"| {nama} | {d['transaksi']} | {d['qty']} | {format_rupiah(d['omzet'])} |")
    baris += ["", f"## {top} Produk Teratas (omzet)", "",
              "| Produk | Transaksi | Qty | Omzet |", "|---|---:|---:|---:|"]
    for nama, d in list(r["per_produk"].items())[:top]:
        baris.append(f"| {nama} | {d['transaksi']} | {d['qty']} | {format_rupiah(d['omzet'])} |")
    baris += ["", "## Per Bulan", "", "| Bulan | Transaksi | Qty | Omzet |", "|---|---:|---:|---:|"]
    for nama, d in r["per_bulan"].items():
        baris.append(f"| {nama} | {d['transaksi']} | {d['qty']} | {format_rupiah(d['omzet'])} |")
    if errors:
        baris += ["", f"## Baris Bermasalah ({len(errors)})", ""]
        baris += [f"- Baris {e['baris']}: {e['error']}" for e in errors]
    return "\n".join(baris) + "\n"


def rekap_kategori_csv(r):
    out = io.StringIO()
    w = csv.writer(out)
    w.writerow(["kategori", "transaksi", "qty", "omzet"])
    for nama, d in r["per_kategori"].items():
        w.writerow([nama, d["transaksi"], d["qty"], round(d["omzet"])])
    return out.getvalue()
