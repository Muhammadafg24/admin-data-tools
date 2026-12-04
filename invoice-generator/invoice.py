"""Logika inti Invoice Generator.

Bikin invoice dari daftar item, hitung subtotal, diskon, PPN 11%,
dan total akhir. Semua validasi input ada di sini, jadi CLI dan
ekspor tinggal pakai kelas ini.

Tanpa library tambahan, cuma Python 3 standar.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import date

PPN_RATE = 0.11  # PPN 11% (UU HPP)

NOMOR_INVOICE_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9\-/]{2,29}$")


class InvoiceError(ValueError):
    """Error kalau data invoice tidak valid."""


def format_rupiah(nilai: int) -> str:
    """Format angka jadi string Rupiah, contoh: 1500000 -> 'Rp1.500.000'."""
    if nilai < 0:
        return "-Rp{:,.0f}".format(-nilai).replace(",", ".")
    return "Rp{:,.0f}".format(nilai).replace(",", ".")


@dataclass
class InvoiceItem:
    """Satu baris item di invoice."""

    deskripsi: str
    jumlah: int
    harga_satuan: int

    def __post_init__(self) -> None:
        if not self.deskripsi or not str(self.deskripsi).strip():
            raise InvoiceError("Deskripsi item tidak boleh kosong.")
        if not isinstance(self.jumlah, int) or isinstance(self.jumlah, bool):
            raise InvoiceError(f"Jumlah item '{self.deskripsi}' harus bilangan bulat.")
        if self.jumlah <= 0:
            raise InvoiceError(f"Jumlah item '{self.deskripsi}' harus lebih dari 0.")
        if not isinstance(self.harga_satuan, int) or isinstance(
            self.harga_satuan, bool
        ):
            raise InvoiceError(
                f"Harga satuan '{self.deskripsi}' harus bilangan bulat (Rupiah)."
            )
        if self.harga_satuan < 0:
            raise InvoiceError(
                f"Harga satuan '{self.deskripsi}' tidak boleh negatif."
            )

    @property
    def total(self) -> int:
        return self.jumlah * self.harga_satuan

    def to_dict(self) -> dict:
        return {
            "deskripsi": self.deskripsi,
            "jumlah": self.jumlah,
            "harga_satuan": self.harga_satuan,
            "total": self.total,
        }


@dataclass
class Invoice:
    """Satu invoice lengkap."""

    nomor: str
    penjual: str
    pembeli: str
    tanggal: str = field(default_factory=lambda: date.today().isoformat())
    jatuh_tempo: str = ""
    items: list[InvoiceItem] = field(default_factory=list)
    diskon_persen: float = 0.0
    pakai_ppn: bool = True
    catatan: str = ""

    def __post_init__(self) -> None:
        if not NOMOR_INVOICE_RE.match(self.nomor or ""):
            raise InvoiceError(
                "Nomor invoice tidak valid (3-30 karakter, huruf/angka/-//)."
            )
        if not self.penjual or not self.penjual.strip():
            raise InvoiceError("Nama penjual tidak boleh kosong.")
        if not self.pembeli or not self.pembeli.strip():
            raise InvoiceError("Nama pembeli tidak boleh kosong.")
        if not _tanggal_valid(self.tanggal):
            raise InvoiceError(f"Tanggal '{self.tanggal}' harus format YYYY-MM-DD.")
        if self.jatuh_tempo and not _tanggal_valid(self.jatuh_tempo):
            raise InvoiceError(
                f"Jatuh tempo '{self.jatuh_tempo}' harus format YYYY-MM-DD."
            )
        if not (0 <= self.diskon_persen <= 100):
            raise InvoiceError("Diskon harus di antara 0 dan 100 persen.")

    def tambah_item(self, deskripsi: str, jumlah: int, harga_satuan: int) -> None:
        """Tambah satu item ke invoice (langsung divalidasi)."""
        self.items.append(InvoiceItem(deskripsi, jumlah, harga_satuan))

    @property
    def subtotal(self) -> int:
        return sum(item.total for item in self.items)

    @property
    def diskon_rupiah(self) -> int:
        return round(self.subtotal * self.diskon_persen / 100)

    @property
    def ppn_rupiah(self) -> int:
        if not self.pakai_ppn:
            return 0
        return round((self.subtotal - self.diskon_rupiah) * PPN_RATE)

    @property
    def total_akhir(self) -> int:
        return self.subtotal - self.diskon_rupiah + self.ppn_rupiah

    def ringkasan(self) -> str:
        """Ringkasan invoice buat ditampilkan di terminal."""
        baris = [
            f"INVOICE {self.nomor}",
            f"Penjual : {self.penjual}",
            f"Pembeli : {self.pembeli}",
            f"Tanggal : {self.tanggal}"
            + (f"  |  Jatuh tempo: {self.jatuh_tempo}" if self.jatuh_tempo else ""),
            "-" * 50,
        ]
        for i, item in enumerate(self.items, 1):
            baris.append(
                f"{i}. {item.deskripsi}  x{item.jumlah}  "
                f"@ {format_rupiah(item.harga_satuan)}  = {format_rupiah(item.total)}"
            )
        baris.append("-" * 50)
        baris.append(f"Subtotal      : {format_rupiah(self.subtotal)}")
        if self.diskon_persen:
            baris.append(
                f"Diskon {self.diskon_persen:g}%   : -{format_rupiah(self.diskon_rupiah)}"
            )
        if self.pakai_ppn:
            baris.append(f"PPN 11%       : {format_rupiah(self.ppn_rupiah)}")
        baris.append(f"TOTAL         : {format_rupiah(self.total_akhir)}")
        return "\n".join(baris)

    def to_dict(self) -> dict:
        return {
            "nomor": self.nomor,
            "penjual": self.penjual,
            "pembeli": self.pembeli,
            "tanggal": self.tanggal,
            "jatuh_tempo": self.jatuh_tempo,
            "items": [item.to_dict() for item in self.items],
            "diskon_persen": self.diskon_persen,
            "pakai_ppn": self.pakai_ppn,
            "catatan": self.catatan,
            "subtotal": self.subtotal,
            "diskon_rupiah": self.diskon_rupiah,
            "ppn_rupiah": self.ppn_rupiah,
            "total_akhir": self.total_akhir,
        }


def _tanggal_valid(teks: str) -> bool:
    try:
        tahun, bulan, hari = (int(b) for b in teks.split("-"))
        date(tahun, bulan, hari)
        return True
    except (ValueError, AttributeError):
        return False


def nomor_invoice_berikutnya(nomor_terakhir: str, prefix: str = "INV") -> str:
    """Bikin nomor invoice berikutnya dari nomor terakhir.

    Contoh: 'INV-2026-0042' -> 'INV-2026-0043'.
    Kalau formatnya tidak dikenal, mulai dari nomor 1 dengan tanggal hari ini.
    """
    cocok = re.match(r"^(.*?)(\d+)$", nomor_terakhir.strip())
    if cocok:
        depan, angka = cocok.groups()
        lebar = len(angka)
        return f"{depan}{int(angka) + 1:0{lebar}d}"
    hari_ini = date.today().strftime("%Y%m")
    return f"{prefix}-{hari_ini}-0001"
