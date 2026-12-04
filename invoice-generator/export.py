"""Ekspor invoice ke HTML (bisa di-print / simpan PDF) dan JSON.

HTML-nya sengaja dibuat rapi dan sederhana: tabel item, rincian
subtotal/diskon/PPN/total, dan tombol print. Tinggal buka di browser.
"""

from __future__ import annotations

import html
import json
from pathlib import Path

from invoice import Invoice, format_rupiah


def ekspor_json(invoice: Invoice, tujuan: str | Path) -> Path:
    """Simpan invoice sebagai file JSON."""
    tujuan = Path(tujuan)
    tujuan.write_text(
        json.dumps(invoice.to_dict(), indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return tujuan


def ekspor_html(invoice: Invoice, tujuan: str | Path) -> Path:
    """Simpan invoice sebagai file HTML yang siap di-print."""
    baris_item = ""
    for i, item in enumerate(invoice.items, 1):
        baris_item += (
            "<tr>"
            f"<td>{i}</td>"
            f"<td>{html.escape(item.deskripsi)}</td>"
            f"<td class='angka'>{item.jumlah}</td>"
            f"<td class='angka'>{format_rupiah(item.harga_satuan)}</td>"
            f"<td class='angka'>{format_rupiah(item.total)}</td>"
            "</tr>\n"
        )

    diskon_html = ""
    if invoice.diskon_persen:
        diskon_html = (
            "<tr><td colspan='4'>Diskon "
            f"{invoice.diskon_persen:g}%</td>"
            f"<td class='angka'>-{format_rupiah(invoice.diskon_rupiah)}</td></tr>"
        )

    ppn_html = ""
    if invoice.pakai_ppn:
        ppn_html = (
            "<tr><td colspan='4'>PPN 11%</td>"
            f"<td class='angka'>{format_rupiah(invoice.ppn_rupiah)}</td></tr>"
        )

    jatuh_tempo_html = ""
    if invoice.jatuh_tempo:
        jatuh_tempo_html = f"<p><strong>Jatuh tempo:</strong> {html.escape(invoice.jatuh_tempo)}</p>"

    catatan_html = ""
    if invoice.catatan:
        catatan_html = f"<p><strong>Catatan:</strong> {html.escape(invoice.catatan)}</p>"

    dokumen = f"""<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="utf-8">
<title>Invoice {html.escape(invoice.nomor)}</title>
<style>
  body {{ font-family: Arial, sans-serif; max-width: 720px; margin: 32px auto; color: #222; }}
  h1 {{ margin-bottom: 0; }}
  .nomor {{ color: #555; margin-top: 4px; }}
  table {{ width: 100%; border-collapse: collapse; margin: 20px 0; }}
  th, td {{ border: 1px solid #bbb; padding: 8px 10px; text-align: left; }}
  th {{ background: #f0f0f0; }}
  .angka {{ text-align: right; }}
  .total td {{ font-weight: bold; background: #f7f7f7; }}
  @media print {{ button {{ display: none; }} }}
</style>
</head>
<body>
<h1>INVOICE</h1>
<p class="nomor">No: {html.escape(invoice.nomor)} &nbsp;|&nbsp; Tanggal: {html.escape(invoice.tanggal)}</p>
<p><strong>Penjual:</strong> {html.escape(invoice.penjual)}<br>
<strong>Pembeli:</strong> {html.escape(invoice.pembeli)}</p>
{jatuh_tempo_html}
<table>
<tr><th>No</th><th>Deskripsi</th><th>Qty</th><th>Harga Satuan</th><th>Total</th></tr>
{baris_item}
<tr><td colspan="4">Subtotal</td><td class="angka">{format_rupiah(invoice.subtotal)}</td></tr>
{diskon_html}
{ppn_html}
<tr class="total"><td colspan="4">TOTAL</td><td class="angka">{format_rupiah(invoice.total_akhir)}</td></tr>
</table>
{catatan_html}
<button onclick="window.print()">Print / Simpan PDF</button>
</body>
</html>
"""
    tujuan = Path(tujuan)
    tujuan.write_text(dokumen, encoding="utf-8")
    return tujuan
