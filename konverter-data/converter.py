"""Logika inti Konverter Data: CSV <-> JSON <-> Excel, plus Markdown & SQL.

Saya bikin ini karena kerjaan admin sering banget bolak-balik format:
data dari Excel diminta jadi JSON buat web, atau sebaliknya.
Semua format dibaca jadi satu bentuk tengah: list of dict + daftar kolom.
"""
import csv
import io
import json
import re
from pathlib import Path

FORMAT_DIDUKUNG = {".csv", ".json", ".xlsx", ".md", ".sql"}
DELIMITER_KANDIDAT = [",", ";", "\t", "|"]


class KonverterError(ValueError):
    pass


def tebak_delimiter(teks):
    """Tebak pemisah CSV. Excel Indonesia biasanya pakai titik koma."""
    baris_pertama = next((b for b in teks.splitlines() if b.strip()), "")
    hitung = {d: baris_pertama.count(d) for d in DELIMITER_KANDIDAT}
    terbaik = max(hitung, key=hitung.get)
    return terbaik if hitung[terbaik] > 0 else ","


def rapikan_header(header):
    """Trim header, yang kosong dikasih nama, yang duplikat dikasih nomor."""
    hasil, terlihat = [], {}
    for i, h in enumerate(header, 1):
        nama = str(h).strip() if h is not None else ""
        if not nama:
            nama = f"kolom_{i}"
        if nama in terlihat:
            terlihat[nama] += 1
            nama = f"{nama}_{terlihat[nama]}"
        else:
            terlihat[nama] = 1
        hasil.append(nama)
    return hasil


def baca_csv(path):
    teks = Path(path).read_text(encoding="utf-8-sig")
    if not teks.strip():
        raise KonverterError("File CSV kosong.")
    delimiter = tebak_delimiter(teks)
    baris = [b for b in csv.reader(io.StringIO(teks), delimiter=delimiter)
             if any(sel.strip() for sel in b)]
    if not baris:
        raise KonverterError("File CSV kosong.")
    kolom = rapikan_header(baris[0])
    data = []
    for nomor, b in enumerate(baris[1:], 2):
        if len(b) != len(kolom):
            raise KonverterError(
                f"Baris {nomor} isinya {len(b)} kolom, headernya {len(kolom)} kolom.")
        data.append({k: v.strip() for k, v in zip(kolom, b)})
    return kolom, data


def ratakan(objek, awalan=""):
    """JSON bersarang diratakan: {'a': {'b': 1}} -> {'a.b': 1}."""
    hasil = {}
    for kunci, nilai in objek.items():
        nama = f"{awalan}.{kunci}" if awalan else str(kunci)
        if isinstance(nilai, dict):
            hasil.update(ratakan(nilai, nama))
        elif isinstance(nilai, list):
            hasil[nama] = "; ".join(str(x) for x in nilai)
        else:
            hasil[nama] = nilai
    return hasil


def baca_json(path):
    try:
        isi = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as e:
        raise KonverterError(f"JSON tidak valid: {e}") from e
    if isinstance(isi, dict):
        # Terima bungkus umum: {"data": [...]} / {"items": [...]}
        for kunci in ("data", "items", "rows"):
            if isinstance(isi.get(kunci), list):
                isi = isi[kunci]
                break
        else:
            isi = [isi]
    if not isinstance(isi, list) or not isi:
        raise KonverterError("JSON harus berupa list berisi objek, dan tidak kosong.")
    if not all(isinstance(x, dict) for x in isi):
        raise KonverterError("Semua isi list JSON harus berupa objek.")
    data = [ratakan(x) for x in isi]
    kolom = []
    for baris in data:
        for k in baris:
            if k not in kolom:
                kolom.append(k)
    for baris in data:  # samakan kolom, yang nggak ada diisi kosong
        for k in kolom:
            baris.setdefault(k, "")
    return kolom, data


def baca_xlsx(path, sheet=None):
    try:
        from openpyxl import load_workbook
    except ImportError as e:
        raise KonverterError("Baca Excel butuh openpyxl: pip install openpyxl") from e
    wb = load_workbook(path, read_only=True, data_only=True)
    if sheet and sheet not in wb.sheetnames:
        raise KonverterError(
            f"Sheet '{sheet}' tidak ada. Pilihan: {', '.join(wb.sheetnames)}")
    ws = wb[sheet] if sheet else wb[wb.sheetnames[0]]
    baris = [b for b in ws.iter_rows(values_only=True)
             if any(sel is not None and str(sel).strip() for sel in b)]
    if not baris:
        raise KonverterError("Sheet Excel kosong.")
    kolom = rapikan_header(list(baris[0]))
    data = []
    for b in baris[1:]:
        sel = list(b) + [None] * (len(kolom) - len(b))
        data.append({k: ("" if v is None else v) for k, v in zip(kolom, sel)})
    return kolom, data


def baca(path, sheet=None):
    ext = Path(path).suffix.lower()
    if ext == ".csv":
        return baca_csv(path)
    if ext == ".json":
        return baca_json(path)
    if ext == ".xlsx":
        return baca_xlsx(path, sheet)
    raise KonverterError(f"Format input '{ext}' belum didukung (csv/json/xlsx).")


_POLA_RIBUAN = re.compile(r"^-?\d{1,3}(\.\d{3})+$")
_POLA_INT = re.compile(r"^-?\d+$")
_POLA_FLOAT = re.compile(r"^-?\d+\.\d+$")


def tebak_tipe(nilai):
    """String dari CSV ditebak jadi angka/boolean/None kalau memang cocok.

    Hati-hati sama nomor HP / kode yang diawali 0: itu tetap string,
    biar nol di depannya nggak hilang.
    """
    if not isinstance(nilai, str):
        return nilai
    teks = nilai.strip()
    if teks == "" or teks.lower() in ("null", "none", "-"):
        return None
    if teks.lower() in ("true", "false"):
        return teks.lower() == "true"
    if _POLA_RIBUAN.match(teks):  # 1.500.000 -> 1500000
        return int(teks.replace(".", ""))
    if _POLA_INT.match(teks) and not (len(teks) > 1 and teks.lstrip("-").startswith("0")):
        return int(teks)
    if _POLA_FLOAT.match(teks):
        return float(teks)
    return teks


def terapkan_tipe(data):
    return [{k: tebak_tipe(v) for k, v in baris.items()} for baris in data]


def tulis_csv(kolom, data, path):
    with open(path, "w", newline="", encoding="utf-8") as f:
        penulis = csv.DictWriter(f, fieldnames=kolom, extrasaction="ignore")
        penulis.writeheader()
        for baris in data:
            penulis.writerow({k: ("" if baris.get(k) is None else baris.get(k, ""))
                              for k in kolom})


def tulis_json(kolom, data, path, infer=True):
    isi = terapkan_tipe(data) if infer else data
    isi = [{k: baris.get(k, "") for k in kolom} for baris in isi]
    Path(path).write_text(json.dumps(isi, ensure_ascii=False, indent=2) + "\n",
                          encoding="utf-8")


def tulis_xlsx(kolom, data, path, infer=True):
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill
    except ImportError as e:
        raise KonverterError("Tulis Excel butuh openpyxl: pip install openpyxl") from e
    isi = terapkan_tipe(data) if infer else data
    wb = Workbook()
    ws = wb.active
    ws.title = "Data"
    ws.append(kolom)
    for sel in ws[1]:
        sel.font = Font(bold=True, color="FFFFFF")
        sel.fill = PatternFill("solid", fgColor="2563EB")
    for baris in isi:
        ws.append([baris.get(k, "") for k in kolom])
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    for i, k in enumerate(kolom, 1):
        terpanjang = max([len(str(k))] +
                         [len(str(b.get(k, ""))) for b in isi[:200]])
        ws.column_dimensions[ws.cell(row=1, column=i).column_letter].width = \
            min(max(terpanjang + 2, 10), 45)
    wb.save(path)


def tulis_markdown(kolom, data, path):
    def aman(v):
        return ("" if v is None else str(v)).replace("|", "\\|").replace("\n", " ")
    baris = ["| " + " | ".join(aman(k) for k in kolom) + " |",
             "| " + " | ".join("---" for _ in kolom) + " |"]
    baris += ["| " + " | ".join(aman(b.get(k, "")) for k in kolom) + " |"
              for b in data]
    Path(path).write_text("\n".join(baris) + "\n", encoding="utf-8")


def _nilai_sql(v):
    v = tebak_tipe(v)
    if v is None:
        return "NULL"
    if isinstance(v, bool):
        return "TRUE" if v else "FALSE"
    if isinstance(v, (int, float)):
        return str(v)
    return "'" + str(v).replace("'", "''") + "'"


def tulis_sql(kolom, data, path, tabel="data"):
    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", tabel):
        raise KonverterError(f"Nama tabel '{tabel}' tidak valid.")
    kolom_sql = ", ".join(f'"{k}"' for k in kolom)
    baris = [f"INSERT INTO {tabel} ({kolom_sql}) VALUES (" +
             ", ".join(_nilai_sql(b.get(k, "")) for k in kolom) + ");"
             for b in data]
    Path(path).write_text("\n".join(baris) + "\n", encoding="utf-8")


def tulis(kolom, data, path, infer=True, tabel="data"):
    ext = Path(path).suffix.lower()
    if ext == ".csv":
        tulis_csv(kolom, data, path)
    elif ext == ".json":
        tulis_json(kolom, data, path, infer)
    elif ext == ".xlsx":
        tulis_xlsx(kolom, data, path, infer)
    elif ext == ".md":
        tulis_markdown(kolom, data, path)
    elif ext == ".sql":
        tulis_sql(kolom, data, path, tabel)
    else:
        raise KonverterError(
            f"Format output '{ext}' belum didukung (csv/json/xlsx/md/sql).")


def ringkasan(kolom, data):
    """Info per kolom: tipe yang paling sering muncul + jumlah kosong."""
    hasil = []
    for k in kolom:
        tipe, kosong = {}, 0
        for baris in data:
            nilai = tebak_tipe(baris.get(k, ""))
            if nilai is None:
                kosong += 1
            else:
                nama = type(nilai).__name__
                tipe[nama] = tipe.get(nama, 0) + 1
        dominan = max(tipe, key=tipe.get) if tipe else "-"
        hasil.append({"kolom": k, "tipe": dominan, "kosong": kosong})
    return hasil
