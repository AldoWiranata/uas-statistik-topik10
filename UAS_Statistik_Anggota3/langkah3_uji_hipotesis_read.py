"""
LANGKAH 3 - Uji hipotesis waktu BACA (uji utama), Topik 10: JSON vs CSV vs Parquet
Anggota 3 (Inferential Statistical Analyst)

Cara pakai (Terminal macOS, venv aktif, dari folder skrip ini):
    python langkah3_uji_hipotesis_read.py "data_bersih/data_bersih.csv"

Keputusan yang sudah dikunci SEBELUM skrip ini dijalankan:
  - alpha = 0,05 (final)
  - d = CSV_Read_ms - Parquet_Read_ms ; H0: mu_d = 0 ; H1: mu_d > 0 (satu arah, "greater")
  - Uji utama   : Wilcoxon signed-rank (normalitas selisih ditolak, Shapiro p = 0,0482)
  - Pembanding  : paired t-test (analisis kekokohan, bukan penentu keputusan)
Skrip hanya membaca data; tidak ada data yang diubah.
"""
import sys

import numpy as np
import pandas as pd
from scipy import stats

ALPHA = 0.05  # dikunci kelompok sebelum p-value dilihat

if len(sys.argv) != 2:
    sys.exit('Pemakaian: python langkah3_uji_hipotesis_read.py "<lokasi data_bersih.csv>"')

df = pd.read_csv(sys.argv[1])
assert len(df) == 30 and df[["CSV_Read_ms", "Parquet_Read_ms"]].notna().all().all()

csv_read = df["CSV_Read_ms"]
pq_read = df["Parquet_Read_ms"]
d = csv_read - pq_read          # positif = Parquet lebih cepat
n = len(d)

print(f"alpha = {ALPHA} | n = {n} | mean d = {d.mean():.4f} ms | median d = {d.median():.4f} ms")
print(f"Selisih positif: {(d > 0).sum()} dari {n} Run | selisih nol: {(d == 0).sum()}")
print(f"Nilai |d| kembar (ties): {n - d.abs().nunique()}")
print("=" * 66)

# 1) Levene - informasi pelengkap (bukan penentu pilihan uji berpasangan)
stat_lev, p_lev = stats.levene(csv_read, pq_read)  # center='median' (Brown-Forsythe)
print("1) LEVENE (info pelengkap) CSV_Read vs Parquet_Read")
print(f"   F = {stat_lev:.4f}, p-value = {p_lev:.4f}")
print(f"   Varians CSV = {csv_read.var(ddof=1):.4f}, Parquet = {pq_read.var(ddof=1):.4f}")
print("-" * 66)

# 2) Wilcoxon signed-rank satu arah (UJI UTAMA)
ranks = stats.rankdata(d.abs())
w_plus = ranks[d > 0].sum()
w_minus = ranks[d < 0].sum()
res_w = stats.wilcoxon(csv_read, pq_read, alternative="greater")
print("2) WILCOXON SIGNED-RANK, satu arah (UJI UTAMA)")
print(f"   W+ (jumlah ranking selisih positif) = {w_plus:.1f}")
print(f"   W- (jumlah ranking selisih negatif) = {w_minus:.1f}")
print(f"   Statistik scipy = {res_w.statistic:.1f}, p-value = {res_w.pvalue:.3e}")
print(f"   Keputusan (p < alpha?): {'TOLAK H0' if res_w.pvalue < ALPHA else 'GAGAL TOLAK H0'}")
print("-" * 66)

# 3) Paired t-test satu arah (PEMBANDING)
t_stat, p_t = stats.ttest_rel(csv_read, pq_read, alternative="greater")
df_t = n - 1
t_krit = stats.t.ppf(1 - ALPHA, df_t)  # nilai kritis satu arah
se = d.std(ddof=1) / np.sqrt(n)
print("3) PAIRED T-TEST, satu arah (PEMBANDING)")
print(f"   t = {t_stat:.4f}, df = {df_t}, p-value = {p_t:.3e}")
print(f"   Cek manual: mean d / (SD d / akar n) = {d.mean() / se:.4f}")
print(f"   Nilai kritis t(0,95; df={df_t}) = {t_krit:.4f}")
print(f"   Keputusan (p < alpha?): {'TOLAK H0' if p_t < ALPHA else 'GAGAL TOLAK H0'}")
print("=" * 66)
print("CI 95% dan effect size dikerjakan di Langkah 4.")
