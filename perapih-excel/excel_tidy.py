"""Logika inti Perapih Excel.

Satu fungsi utama: rapikan_workbook() — baca file .xlsx yang kotor,
rapikan tiap sheet, tulis file baru + sheet "Ringkasan".

Yang dirapikan per sheet:
- Header jadi snake_case, spasi di ujung dihapus.
- Spasi berlebih di tiap sel teks dirapikan.
- Baris yang isinya kosong semua dihapus.
- Baris duplikat dihapus (dihitung, dilaporin).
- Kolom yang namanya mengandung "tanggal"/"date" diusahakan jadi
  format tanggal YYYY-MM-DD kalau isinya bisa dibaca sebagai tanggal.
- Header dibikin tebal + filter, baris header dibekukan (freeze),
  lebar kolom disesuaikan otomatis.

Fungsi ini sengaja dipisah dari CLI supaya bisa dipakai ulang
atau dites tanpa jalanin terminal.
"""

from __future__ import annotations

import re
from datetime import date, datetime
from pathlib import Path

from openpyxl import load_workbook
from openpyxl.styles import Font
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.worksheet import Worksheet

TANGGAL_KEYWORDS = ("tanggal", "date", "tgl")


def normalisasi_header(teks) -> str:
    """Ubah header jadi snake_case yang rapi.

    Contoh: " Nama Pelanggan " -> "nama_pelanggan"
             "No.HP" -> "no_hp"
    """
    if teks is None:
        return ""
    teks = str(teks).strip()
    teks = teks.replace(".", "_").replace("-", "_")
    teks = re.sub(r"\s+", "_", teks)
    teks = re.sub(r"_+", "_", teks)
    return teks.strip("_").lower()


def rapikan_teks(nilai):
    """Rapikan isi sel teks: buang spasi ujung + spasi ganda di tengah."""
    if isinstance(nilai, str):
        return re.sub(r"\s+", " ", nilai).strip()
    return nilai


def coba_jadi_tanggal(nilai):
    """Coba ubah nilai jadi date. Kalau gagal, kembalikan apa adanya.

    Yang diterima: objek date/datetime, atau string "DD/MM/YYYY",
    "DD-MM-YYYY", "YYYY-MM-DD".
    """
    if isinstance(nilai, datetime):
        return nilai.date()
    if isinstance(nilai, date):
        return nilai
    if isinstance(nilai, str):
        teks = nilai.strip()
        for fmt in ("%d/%m/%Y", "%d-%m-%Y", "%Y-%m-%d", "%d %b %Y", "%d %B %Y"):
            try:
                return datetime.strptime(teks, fmt).date()
            except ValueError:
                continue
    return nilai


def _baris_kosong(baris) -> bool:
    return all(v is None or (isinstance(v, str) and v.strip() == "") for v in baris)


def _kunci_duplikat(baris) -> tuple:
    """Kunci buat deteksi duplikat: isi baris, teks di-lowercase-kan."""
    kunci = []
    for v in baris:
        if isinstance(v, str):
            kunci.append(v.strip().lower())
        else:
            kunci.append(v)
    return tuple(kunci)


def rapikan_sheet(ws: Worksheet) -> dict:
    """Rapikan satu sheet di tempat. Kembalikan statistiknya."""
    statistik = {
        "baris_awal": 0,
        "baris_akhir": 0,
        "baris_kosong_dihapus": 0,
        "duplikat_dihapus": 0,
    }

    baris_data = list(ws.iter_rows(values_only=True))
    if not baris_data:
        return statistik

    statistik["baris_awal"] = len(baris_data) - 1  # tanpa header

    header = [normalisasi_header(h) for h in baris_data[0]]

    # Kolom tanggal: header yang mengandung kata tanggal/date/tgl
    kolom_tanggal = {
        i for i, h in enumerate(header)
        if any(k in h for k in TANGGAL_KEYWORDS)
    }

    baris_bersih = []
    terlihat = set()
    for baris in baris_data[1:]:
        baris = [rapikan_teks(v) for v in baris]
        if _baris_kosong(baris):
            statistik["baris_kosong_dihapus"] += 1
            continue
        for i in kolom_tanggal:
            if i < len(baris):
                baris[i] = coba_jadi_tanggal(baris[i])
        kunci = _kunci_duplikat(baris)
        if kunci in terlihat:
            statistik["duplikat_dihapus"] += 1
            continue
        terlihat.add(kunci)
        baris_bersih.append(baris)

    # Tulis ulang sheet dari nol
    ws.delete_rows(1, ws.max_row)
    ws.append(header)
    for baris in baris_bersih:
        ws.append(baris)

    statistik["baris_akhir"] = len(baris_bersih)

    # Format tanggal jadi YYYY-MM-DD biar konsisten
    for i in kolom_tanggal:
        for row in ws.iter_rows(min_row=2, min_col=i + 1, max_col=i + 1):
            for cell in row:
                if isinstance(cell.value, (date, datetime)):
                    cell.number_format = "YYYY-MM-DD"

    # Header tebal + filter + freeze + lebar kolom otomatis
    for cell in ws[1]:
        cell.font = Font(bold=True)
    if ws.max_row > 1:
        ws.auto_filter.ref = ws.dimensions
    ws.freeze_panes = "A2"
    for col_idx, lebar in _lebar_kolom(ws).items():
        ws.column_dimensions[get_column_letter(col_idx)].width = lebar

    return statistik


def _lebar_kolom(ws: Worksheet) -> dict:
    """Lebar kolom = panjang isi terpanjang + 2, dibatasi 10–40."""
    lebar = {}
    for row in ws.iter_rows(values_only=True):
        for i, v in enumerate(row, start=1):
            panjang = len(str(v)) if v is not None else 0
            lebar[i] = max(lebar.get(i, 0), min(max(panjang + 2, 10), 40))
    return lebar


def rapikan_workbook(path_masuk: str | Path, path_keluar: str | Path | None = None) -> dict:
    """Rapikan semua sheet di workbook. Kembalikan laporan per sheet.

    path_keluar default: nama file sama + "-rapi" sebelum .xlsx.
    Sheet lama bernama "Ringkasan" (kalau ada) diganti dengan yang baru.
    """
    path_masuk = Path(path_masuk)
    if path_masuk.suffix.lower() != ".xlsx":
        raise ValueError("File harus .xlsx (Excel modern), bukan .xls atau .csv")
    if not path_masuk.exists():
        raise FileNotFoundError(f"File nggak ketemu: {path_masuk}")

    if path_keluar is None:
        path_keluar = path_masuk.with_name(f"{path_masuk.stem}-rapi.xlsx")
    path_keluar = Path(path_keluar)

    wb = load_workbook(path_masuk)
    laporan = {}

    # Sheet "Ringkasan" lama dihapus dulu biar nggak dobel
    if "Ringkasan" in wb.sheetnames:
        del wb["Ringkasan"]

    for nama in wb.sheetnames:
        laporan[nama] = rapikan_sheet(wb[nama])

    # Sheet ringkasan di depan
    ringkasan = wb.create_sheet("Ringkasan", 0)
    ringkasan.append(["sheet", "baris_awal", "baris_kosong_dihapus",
                      "duplikat_dihapus", "baris_akhir"])
    for cell in ringkasan[1]:
        cell.font = Font(bold=True)
    for nama, stat in laporan.items():
        ringkasan.append([nama, stat["baris_awal"],
                          stat["baris_kosong_dihapus"],
                          stat["duplikat_dihapus"], stat["baris_akhir"]])
    for col_idx, lebar in _lebar_kolom(ringkasan).items():
        ringkasan.column_dimensions[get_column_letter(col_idx)].width = lebar
    ringkasan.freeze_panes = "A2"

    wb.save(path_keluar)
    return {"file_keluar": str(path_keluar), "sheet": laporan}
