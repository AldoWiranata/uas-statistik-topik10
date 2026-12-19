"""
ANALISIS INFERENSIAL - Topik 10: Perbandingan Format Serialisasi Data
JSON vs CSV vs Apache Parquet | Mata Kuliah Statistik (PIF251314), UIN Suska Riau
Peran: Anggota 3 (Inferential Statistical Analyst)

Cara pakai (Terminal macOS, venv aktif, dari folder skrip ini):
    python analisis_inferensial.py "data_bersih/data_bersih.csv" ["ukuran_file.csv"]

Keputusan yang dikunci kelompok SEBELUM p-value dilihat:
  alpha = 0,05 | d = CSV - Parquet | H0: mu_d = 0 ; H1: mu_d > 0 (satu arah)
  (setara H1 dosen: mu_Parquet < mu_CSV)
  Uji utama (Read): Wilcoxon signed-rank satu arah; pembanding: paired t-test.
  Write = analisis tambahan (di luar hipotesis dosen).

Skrip ini hanya MEMBACA data. Ringkasan angka ditulis ke berkas baru
hasil_inferensial.csv di folder tempat skrip dijalankan; data asli tidak diubah.
"""
import sys

import numpy as np
import pandas as pd
from scipy import stats

ALPHA = 0.05

if len(sys.argv) not in (2, 3):
    sys.exit('Pemakaian: python analisis_inferensial.py "<data_bersih.csv>" ["<ukuran_file.csv>"]')

df = pd.read_csv(sys.argv[1])
kolom = ["Run", "CSV_Read_ms", "Parquet_Read_ms", "CSV_Write_ms", "Parquet_Write_ms"]
assert all(k in df.columns for k in kolom), "Kolom tidak sesuai template"
assert len(df) == 30, f"Jumlah baris {len(df)}, seharusnya 30"
assert df[kolom].notna().all().all(), "Ada sel kosong"


def null_cdf_signed_rank(n):
    """Distribusi W+ di bawah H0 (tanpa nilai kembar)."""
    counts = np.zeros(n * (n + 1) // 2 + 1)
    counts[0] = 1.0
    for r in range(1, n + 1):
        counts[r:] = counts[r:] + counts[:-r].copy()
    return np.cumsum(counts / counts.sum())


def hodges_lehmann(d, alpha=0.05):
    """Estimasi Hodges-Lehmann + CI Wilcoxon (cara yang sama dengan R: wilcox.test conf.int)."""
    d = np.asarray(d)
    n = len(d)
    i, j = np.triu_indices(n)
    walsh = np.sort((d[i] + d[j]) / 2.0)
    cdf = null_cdf_signed_rank(n)
    qu = max(int(np.searchsorted(cdf, alpha / 2.0)), 1)
    ql = n * (n + 1) // 2 - qu
    return float(np.median(walsh)), float(walsh[qu - 1]), float(walsh[ql]), float(1 - 2 * cdf[qu - 1])


def analisis(label, csv, pq):
    d_raw = csv - pq
    d = d_raw.round(2)  # data dicatat 0,01 ms; hanya untuk hitung kembar dan rata-rata Walsh
    n, dfree = len(d_raw), len(d_raw) - 1
    mean_d, sd_d = d_raw.mean(), d_raw.std(ddof=1)
    se = sd_d / np.sqrt(n)

    print("=" * 72)
    print(label)
    print("=" * 72)
    print(f"n = {n} | mean d = {mean_d:.4f} | median d = {d_raw.median():.4f} | SD d = {sd_d:.4f} (ms)")
    print(f"Selisih positif: {(d_raw > 0).sum()} dari {n} Run | pasangan |d| kembar: {n - d.abs().nunique()}")

    # 1. Asumsi
    W, p_sw = stats.shapiro(d_raw)
    F, p_lev = stats.levene(csv, pq)  # center = median (Brown-Forsythe)
    print(f"\n[Asumsi] Shapiro-Wilk selisih: W = {W:.4f}, p = {p_sw:.4f}, skewness = {d_raw.skew():.4f}")
    print(f"[Asumsi] Levene (info, data berpasangan): F = {F:.4f}, p = {p_lev:.4f}; "
          f"varians CSV = {csv.var(ddof=1):.4f}, Parquet = {pq.var(ddof=1):.4f}")

    # 2. Uji hipotesis satu arah (alternative = "greater" karena d = CSV - Parquet)
    ranks = stats.rankdata(d_raw.abs())
    w_plus, w_minus = ranks[d_raw > 0].sum(), ranks[d_raw < 0].sum()
    res_w = stats.wilcoxon(csv, pq, alternative="greater")
    t_stat, p_t = stats.ttest_rel(csv, pq, alternative="greater")
    t_krit = stats.t.ppf(1 - ALPHA, dfree)
    print(f"\n[Uji] Wilcoxon (satu arah): W+ = {w_plus:.1f}, W- = {w_minus:.1f}, p = {res_w.pvalue:.3e} -> "
          f"{'TOLAK H0' if res_w.pvalue < ALPHA else 'GAGAL TOLAK H0'}")
    print(f"[Uji] Paired t (satu arah): t = {t_stat:.4f}, df = {dfree}, "
          f"t kritis = {t_krit:.4f}, p = {p_t:.3e} -> {'TOLAK H0' if p_t < ALPHA else 'GAGAL TOLAK H0'}")

    # 3. CI dan effect size
    t975 = stats.t.ppf(0.975, dfree)
    lo, hi = mean_d - t975 * se, mean_d + t975 * se
    lo_s, hi_s = stats.t.interval(0.95, dfree, loc=mean_d, scale=se)
    assert abs(lo - lo_s) < 1e-9 and abs(hi - hi_s) < 1e-9, "CI tidak cocok dengan scipy"
    dz = mean_d / sd_d
    r_rb = (w_plus - w_minus) / (w_plus + w_minus)
    hl, hl_lo, hl_hi, tingkat = hodges_lehmann(d.values, ALPHA)
    pct = 100 * mean_d / csv.mean()
    print(f"\n[CI] CI 95% rata-rata selisih = [{lo:.4f}, {hi:.4f}] (t(0,975; {dfree}) = {t975:.4f}, SE = {se:.4f})")
    print(f"[CI] Hodges-Lehmann = {hl:.4f}; CI Wilcoxon = [{hl_lo:.4f}, {hl_hi:.4f}] (tercapai {tingkat * 100:.2f}%)")
    print(f"[ES] Cohen's d berpasangan = {dz:.4f} | rank-biserial = {r_rb:.4f}")
    print(f"[Praktis] Penurunan waktu = {pct:.2f}% dari rata-rata CSV ({csv.mean():.4f} ms); "
          f"CSV/Parquet = {csv.mean() / pq.mean():.2f} kali")

    return {
        "Analisis": label.split(":")[0], "n": n, "mean_d_ms": round(mean_d, 4), "median_d_ms": round(d_raw.median(), 4),
        "SD_d_ms": round(sd_d, 4), "Shapiro_W": round(W, 4), "Shapiro_p": round(p_sw, 4),
        "Levene_F": round(F, 4), "Levene_p": round(p_lev, 4),
        "Wilcoxon_Wplus": w_plus, "Wilcoxon_p": res_w.pvalue, "t": round(t_stat, 4), "df": dfree,
        "t_kritis": round(t_krit, 4), "t_p": p_t,
        "CI95_bawah": round(lo, 4), "CI95_atas": round(hi, 4),
        "HL_ms": round(hl, 4), "HL_CI_bawah": round(hl_lo, 4), "HL_CI_atas": round(hl_hi, 4),
        "Cohen_d_berpasangan": round(dz, 4), "Rank_biserial": round(r_rb, 4),
        "Penurunan_pct": round(pct, 2),
    }


baris = [
    analisis("A. WAKTU BACA (UJI UTAMA): d = CSV_Read - Parquet_Read", df["CSV_Read_ms"], df["Parquet_Read_ms"]),
    analisis("B. WAKTU TULIS (ANALISIS TAMBAHAN, di luar hipotesis dosen): d = CSV_Write - Parquet_Write",
             df["CSV_Write_ms"], df["Parquet_Write_ms"]),
]

if len(sys.argv) == 3:
    uk = pd.read_csv(sys.argv[2]).set_index("Format")["Ukuran_MB"]
    print("\n" + "=" * 72)
    print("C. UKURAN FILE (MB)")
    print("=" * 72)
    for f in ["CSV", "JSON", "Parquet"]:
        print(f"   {f:8s}: {uk[f]:.2f} MB")
    print(f"   Parquet / CSV  = {100 * uk['Parquet'] / uk['CSV']:.1f}% (hemat {100 * (1 - uk['Parquet'] / uk['CSV']):.1f}%)")
    print(f"   Parquet / JSON = {100 * uk['Parquet'] / uk['JSON']:.1f}% (hemat {100 * (1 - uk['Parquet'] / uk['JSON']):.1f}%)")

pd.DataFrame(baris).to_csv("hasil_inferensial.csv", index=False)
print("\nRingkasan angka disimpan ke hasil_inferensial.csv")
