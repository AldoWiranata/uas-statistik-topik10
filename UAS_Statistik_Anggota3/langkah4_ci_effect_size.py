"""
LANGKAH 4 - Confidence interval, effect size, dan analisis tambahan Write
Topik 10: JSON vs CSV vs Parquet | Anggota 3 (Inferential Statistical Analyst)

Cara pakai (Terminal macOS, venv aktif, dari folder skrip ini):
    python langkah4_ci_effect_size.py "data_bersih/data_bersih.csv"

Keputusan terkunci: alpha = 0,05 | d = CSV - Parquet | H1: mu_d > 0 (satu arah)
Bagian A = waktu BACA (uji utama). Bagian B = waktu TULIS (ANALISIS TAMBAHAN).
Skrip hanya membaca data; tidak ada data yang diubah.
"""
import sys

import numpy as np
import pandas as pd
from scipy import stats

ALPHA = 0.05

if len(sys.argv) != 2:
    sys.exit('Pemakaian: python langkah4_ci_effect_size.py "<lokasi data_bersih.csv>"')

df = pd.read_csv(sys.argv[1])
assert len(df) == 30


def signed_rank_null_cdf(n):
    """Distribusi W+ di bawah H0 (tanpa nilai kembar) lewat penghitungan kombinasi."""
    max_w = n * (n + 1) // 2
    counts = np.zeros(max_w + 1)
    counts[0] = 1.0
    for r in range(1, n + 1):
        counts[r:] = counts[r:] + counts[:-r].copy()
    return np.cumsum(counts / counts.sum())


def hodges_lehmann(d, alpha=0.05):
    """Estimasi Hodges-Lehmann (median rata-rata Walsh) + CI Wilcoxon (cara yang sama dgn R)."""
    d = np.asarray(d)
    n = len(d)
    i, j = np.triu_indices(n)                    # semua pasangan i <= j
    walsh = np.sort((d[i] + d[j]) / 2.0)         # n(n+1)/2 rata-rata Walsh
    hl = float(np.median(walsh))
    cdf = signed_rank_null_cdf(n)
    qu = int(np.searchsorted(cdf, alpha / 2.0))  # kuantil terkecil dengan P(W<=x) >= alpha/2
    qu = max(qu, 1)
    ql = n * (n + 1) // 2 - qu
    lo, hi = float(walsh[qu - 1]), float(walsh[ql])
    tingkat = 1.0 - 2.0 * cdf[qu - 1]            # tingkat kepercayaan yang benar-benar dicapai
    return hl, lo, hi, tingkat


def analisis(judul, csv, pq):
    d_raw = csv - pq                    # untuk uji scipy (sama dengan Langkah 3)
    d = d_raw.round(2)                  # data dicatat 0,01 ms; hanya utk hitung kembar & Walsh
    n = len(d_raw)
    dfree = n - 1
    mean_d, sd_d = d_raw.mean(), d_raw.std(ddof=1)
    se = sd_d / np.sqrt(n)

    print("=" * 70)
    print(judul)
    print("=" * 70)
    print(f"n = {n} | mean d = {mean_d:.4f} ms | median d = {d_raw.median():.4f} ms | SD d = {sd_d:.4f} ms")
    print(f"Selisih positif: {(d_raw > 0).sum()} dari {n} Run | pasangan |d| kembar: {n - d.abs().nunique()}")

    # 1) CI 95% rata-rata selisih (rumus Anggota 2): mean +/- t(0,975; df) x SD / akar n
    t975 = stats.t.ppf(0.975, dfree)
    lo, hi = mean_d - t975 * se, mean_d + t975 * se
    lo_s, hi_s = stats.t.interval(0.95, dfree, loc=mean_d, scale=se)   # cek silang
    assert abs(lo - lo_s) < 1e-9 and abs(hi - hi_s) < 1e-9
    print("\n1) CI 95% rata-rata selisih (rumus: mean +/- t(0,975; df) x SD/akar n)")
    print(f"   t(0,975; df={dfree}) = {t975:.4f} | SE = {se:.4f}")
    print(f"   CI 95% dua sisi = [{lo:.4f}, {hi:.4f}] ms   (cocok dgn scipy.stats.t.interval)")
    t95 = stats.t.ppf(0.95, dfree)
    print(f"   Batas bawah satu sisi 95% (selaras uji satu arah) = {mean_d - t95 * se:.4f} ms")

    # 2) Effect size
    dz = mean_d / sd_d
    res_w = stats.wilcoxon(csv, pq, alternative="greater")
    ranks = stats.rankdata(d_raw.abs())
    w_plus, w_minus = ranks[d_raw > 0].sum(), ranks[d_raw < 0].sum()
    r_rb = (w_plus - w_minus) / (w_plus + w_minus)
    print("\n2) Effect size")
    print(f"   Cohen's d (data berpasangan, d_z = mean d / SD d) = {dz:.4f}")
    print(f"   Rank-biserial (Wilcoxon) = (W+ - W-)/(W+ + W-) = {r_rb:.4f}")

    # 3) Hodges-Lehmann dan CI Wilcoxon
    hl, hl_lo, hl_hi, tingkat = hodges_lehmann(d.values, ALPHA)
    print("\n3) Estimasi Hodges-Lehmann (pasangan dengan Wilcoxon)")
    print(f"   HL = {hl:.4f} ms | CI Wilcoxon = [{hl_lo:.4f}, {hl_hi:.4f}] ms "
          f"(tingkat kepercayaan tercapai {tingkat * 100:.2f}%)")

    # 4) Signifikansi praktis
    persen_mean = 100 * mean_d / csv.mean()
    persen_run = 100 * (d_raw / csv)
    print("\n4) Signifikansi praktis")
    print(f"   Penurunan waktu (berdasar rata-rata) = {persen_mean:.2f}% dari rata-rata CSV ({csv.mean():.4f} ms)")
    print(f"   Penurunan per Run: median {persen_run.median():.2f}%, min {persen_run.min():.2f}%, maks {persen_run.max():.2f}%")
    print(f"   Rata-rata CSV / rata-rata Parquet = {csv.mean() / pq.mean():.2f} kali")

    # 5) Pengulangan hasil uji (sama dengan Langkah 3), supaya satu laporan utuh
    t_stat, p_t = stats.ttest_rel(csv, pq, alternative="greater")
    print("\n5) Uji hipotesis (satu arah, alpha = 0,05)")
    print(f"   Wilcoxon: W+ = {w_plus:.1f}, p = {res_w.pvalue:.3e} -> "
          f"{'TOLAK H0' if res_w.pvalue < ALPHA else 'GAGAL TOLAK H0'}")
    print(f"   Paired t: t = {t_stat:.4f}, df = {dfree}, p = {p_t:.3e} -> "
          f"{'TOLAK H0' if p_t < ALPHA else 'GAGAL TOLAK H0'}")


analisis("A. WAKTU BACA (UJI UTAMA): d = CSV_Read - Parquet_Read",
         df["CSV_Read_ms"], df["Parquet_Read_ms"])
print()
analisis("B. WAKTU TULIS (ANALISIS TAMBAHAN, bukan hipotesis dosen): d = CSV_Write - Parquet_Write",
         df["CSV_Write_ms"], df["Parquet_Write_ms"])
