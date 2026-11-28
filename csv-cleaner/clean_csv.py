#!/usr/bin/env python3
"""CSV Cleaner - bersihin file CSV kotor jadi rapi.

Pakai: python3 clean_csv.py input.csv output.csv
- Header diubah ke snake_case, spasi di ujung dihapus
- Baris kosong dihapus, baris duplikat dihapus
- Spasi berlebih di tiap sel dirapikan
Tanpa library tambahan, jalan di Python 3.8+.
"""
import csv, re, sys
from pathlib import Path

def clean_header(name):
    name = name.strip().lower()
    name = re.sub(r"[^a-z0-9]+", "_", name).strip("_")
    return name or "kolom"

def main():
    if len(sys.argv) != 3:
        print("Pakai: python3 clean_csv.py input.csv output.csv")
        sys.exit(1)
    inp, outp = Path(sys.argv[1]), Path(sys.argv[2])
    with open(inp, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        headers = [clean_header(h or "") for h in (reader.fieldnames or [])]
        rows, seen, duplikat = [], set(), 0
        for row in reader:
            cleaned = {h: (row.get(orig, "") or "").strip() for h, orig in zip(headers, reader.fieldnames or [])}
            cleaned = {k: re.sub(r"\s+", " ", v) for k, v in cleaned.items()}
            if not any(cleaned.values()):
                continue
            key = tuple(cleaned.values())
            if key in seen:
                duplikat += 1
                continue
            seen.add(key)
            rows.append(cleaned)
    with open(outp, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=headers)
        w.writeheader()
        w.writerows(rows)
    print(f"Selesai: {len(rows)} baris bersih, {duplikat} duplikat dihapus -> {outp}")

if __name__ == "__main__":
    main()
