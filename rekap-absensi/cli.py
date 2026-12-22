#!/usr/bin/env python3
"""CLI rekap absensi: baca CSV, tampilkan ringkasan, ekspor rekap + laporan error."""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from absensi import Aturan, baca_csv, error_ke_csv, parse_jam, ringkasan_ke_csv


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Rekap absensi karyawan dari file CSV")
    p.add_argument("file", help="file CSV absensi (nama,tanggal,status,jam_masuk,jam_pulang)")
    p.add_argument("--jam-masuk", default="08:00", help="jam masuk standar, mis. 08:00")
    p.add_argument("--jam-pulang", default="17:00", help="jam pulang standar, mis. 17:00")
    p.add_argument("--toleransi", type=int, default=15, help="toleransi telat (menit)")
    p.add_argument("--istirahat", type=int, default=60, help="istirahat yang dikurangi (menit)")
    p.add_argument("-o", "--output", default="rekap-absensi.csv", help="file CSV hasil rekap")
    p.add_argument("--error-output", default="laporan-error-absensi.csv",
                   help="file CSV laporan baris bermasalah")
    args = p.parse_args(argv)

    try:
        aturan = Aturan(parse_jam(args.jam_masuk), parse_jam(args.jam_pulang),
                        args.toleransi, args.istirahat)
        teks = Path(args.file).read_text(encoding="utf-8-sig")
        hasil = baca_csv(teks, aturan)
    except (OSError, ValueError) as e:
        print(f"Gagal: {e}", file=sys.stderr)
        return 1

    print(f"Baris valid: {len(hasil.baris)} | baris bermasalah: {len(hasil.error)}")
    print(f"{'Nama':<22} {'Hadir':>5} {'Telat':>6} {'Lembur':>8} {'Kerja':>8}  Rata-rata masuk")
    for r in hasil.ringkasan:
        print(f"{r['nama']:<22} {r['hadir']:>5} {r['total_telat_menit']:>4}m "
              f"{r['total_lembur_jam']:>7}j {r['total_kerja_jam']:>7}j  {r['rata_rata_masuk']}")
    Path(args.output).write_text(ringkasan_ke_csv(hasil.ringkasan), encoding="utf-8")
    print(f"Rekap ditulis ke {args.output}")
    if hasil.error:
        Path(args.error_output).write_text(error_ke_csv(hasil.error), encoding="utf-8")
        print(f"Laporan error ditulis ke {args.error_output} "
              f"({len(hasil.error)} baris perlu diperbaiki)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
