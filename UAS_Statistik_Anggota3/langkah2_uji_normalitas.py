"""
LANGKAH 2 - Uji normalitas (Shapiro-Wilk) pada SELISIH berpasangan
Topik 10: JSON vs CSV vs Parquet  |  Anggota 3 (Inferential Statistical Analyst)

Cara pakai (Command Prompt, dari folder yang sama dengan skrip ini):
    python langkah2_uji_normalitas.py "data_bersih\\data_bersih.csv"

Skrip ini HANYA membaca data. Tidak ada data yang diubah atau ditulis ulang.
Keputusan (normal / tidak normal) sengaja TIDAK dibuat di sini, karena
taraf signifikansi (alpha) harus ditetapkan kelompok lebih dulu.
"""
import sys

import pandas as pd
from scipy import stats

if len(sys.argv) != 2:
    sys.exit('Pemakaian: python langkah2_uji_normalitas.py "<lokasi data_bersih.csv>"')

df = pd.read_csv(sys.argv[1])

# Cek struktur sebelum menghitung
kolom_wajib = ["Run", "CSV_Read_ms", "Parquet_Read_ms", "CSV_Write_ms", "Parquet_Write_ms"]
assert all(k in df.columns for k in kolom_wajib), "Kolom tidak sesuai template"
assert len(df) == 30, f"Jumlah baris {len(df)}, seharusnya 30"
assert df[kolom_wajib].notna().all().all(), "Ada sel kosong"

# Selisih berpasangan per Run: d = CSV - Parquet (positif = Parquet lebih cepat)
d_read = df["CSV_Read_ms"] - df["Parquet_Read_ms"]
d_write = df["CSV_Write_ms"] - df["Parquet_Write_ms"]

print("UJI SHAPIRO-WILK pada selisih berpasangan d = CSV - Parquet")
print("H0: selisih berdistribusi normal | H1: selisih tidak berdistribusi normal")
print("-" * 62)
for nama, d in [("Read ", d_read), ("Write", d_write)]:
    W, p = stats.shapiro(d)
    print(f"{nama}: n = {len(d)}, W = {W:.4f}, p-value = {p:.4f}, skewness = {d.skew():.4f}")
print("-" * 62)
print("Catatan: p-value kecil -> ada bukti selisih menyimpang dari normal.")
