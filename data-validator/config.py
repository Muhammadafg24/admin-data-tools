# Aturan validasi data pelanggan (bisa diubah sesuai kebutuhan).
# Semua kolom di bawah merujuk ke header CSV input.

# Kolom yang wajib diisi (tidak boleh kosong)
REQUIRED_FIELDS = ["nama", "email", "no_hp"]

# Kolom yang dicek format email-nya
EMAIL_FIELDS = ["email"]

# Kolom yang dicek format nomor HP Indonesia-nya
PHONE_FIELDS = ["no_hp"]

# Kolom tanggal, format yang diterima: YYYY-MM-DD atau DD/MM/YYYY
DATE_FIELDS = ["tanggal_daftar"]

# Kombinasi kolom yang tidak boleh duplikat antar baris.
# Setiap entri adalah satu "kunci duplikat" (tuple kolom).
DUPLICATE_KEYS = [
    ("email",),
    ("no_hp",),
]

# Panjang nomor HP Indonesia (tanpa kode negara, diawali 08):
# minimal 10 digit, maksimal 13 digit. Contoh valid: 081234567890
PHONE_MIN_DIGITS = 10
PHONE_MAX_DIGITS = 13
