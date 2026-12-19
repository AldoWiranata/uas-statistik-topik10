"""
Tahap 7 - Visualisasi data (HANYA MEMBACA data; menulis PNG ke grafik/).
Keluaran (7 gambar):
  g1_boxplot_read.png, g2_boxplot_write.png, g3_histogram.png, g4_mean_ci95.png,
  g5_nilai_per_run.png, g6_qqplot.png, g7_ukuran_file.png
Outlier ditandai dengan aturan yang sama dengan Tahap 5 (Tukey IQR 1,5).
"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")                      # menyimpan ke file, tanpa membuka jendela
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import ScalarFormatter
from scipy import stats

BASE = Path(__file__).resolve().parent.parent
MENTAH = BASE / "data_mentah"
BERSIH = BASE / "data_bersih"
GRAFIK = BASE / "grafik"
GRAFIK.mkdir(exist_ok=True)

df = pd.read_csv(BERSIH / "data_bersih_lengkap.csv")
uk = pd.read_csv(MENTAH / "ukuran_file.csv")
assert len(df) == 30

WARNA = {"CSV": "#0072B2", "Parquet": "#E69F00", "JSON": "#009E73"}
MERAH = "#D55E00"
READ = [("CSV", "CSV_Read_ms", "CSV"), ("Parquet", "Parquet_Read_ms", "Parquet"),
        ("JSON", "JSON_Read_ms", "JSON")]
WRITE = [("CSV", "CSV_Write_ms", "CSV"), ("Parquet", "Parquet_Write_ms", "Parquet"),
         ("JSON", "JSON_Write_ms", "JSON (tambahan)")]
rng = np.random.default_rng(42)

plt.rcParams.update({
    "font.size": 10, "axes.grid": True, "grid.alpha": 0.3,
    "axes.spines.top": False, "axes.spines.right": False,
})

def koma(v, n=2):
    return f"{v:.{n}f}".replace(".", ",")

def outlier(x):
    q1, q3 = x.quantile(0.25), x.quantile(0.75)
    iqr = q3 - q1
    return (x < q1 - 1.5 * iqr) | (x > q3 + 1.5 * iqr)

def simpan(fig, nama):
    fig.savefig(GRAFIK / nama, dpi=200, bbox_inches="tight")
    plt.close(fig)
    print(f"   tersimpan: grafik/{nama}")

# ---------------- G1 dan G2: boxplot + sebaran titik ----------------
def boxplot_operasi(daftar, judul, nama_file):
    fig, axes = plt.subplots(1, 3, figsize=(12, 5))
    for ax, (fmt, kol, nama) in zip(axes, daftar):
        x = df[kol]
        out = outlier(x)
        bp = ax.boxplot(x, positions=[1], widths=0.5, showfliers=False,
                        patch_artist=True, whis=1.5)
        bp["boxes"][0].set(facecolor=WARNA[fmt], alpha=0.35, edgecolor=WARNA[fmt])
        for w in bp["whiskers"] + bp["caps"]:
            w.set(color=WARNA[fmt])
        bp["medians"][0].set(color="black", linewidth=2)
        jit = rng.uniform(-0.13, 0.13, len(x))
        ax.scatter(1 + jit[~out.values], x[~out], s=18, color=WARNA[fmt],
                   edgecolor="white", linewidth=0.4, zorder=3)
        ax.scatter(1 + jit[out.values], x[out], s=36, color=MERAH,
                   edgecolor="black", linewidth=0.5, zorder=4)
        for j, v, r in zip(jit[out.values], x[out], df["Run"][out]):
            ax.annotate(f"Run {r}", (1 + j, v), xytext=(9, 0),
                        textcoords="offset points", fontsize=8, va="center")
        ax.scatter([1], [x.mean()], marker="D", s=45, color="white",
                   edgecolor="black", zorder=5)
        ax.set_xticks([])
        ax.set_xlim(0.5, 1.5)
        ax.set_title(nama)
        ax.set_ylabel("Waktu (ms)")
    handel = [
        Line2D([0], [0], color="black", lw=2, label="Median"),
        Line2D([0], [0], marker="D", color="w", markeredgecolor="black", markersize=7, label="Mean"),
        Line2D([0], [0], marker="o", color="w", markerfacecolor=MERAH, markeredgecolor="black", markersize=7, label="Outlier (Tukey IQR 1,5)"),
    ]
    fig.legend(handles=handel, loc="lower center", ncol=3, frameon=False)
    fig.suptitle(judul, fontsize=12, y=0.99)
    fig.text(0.5, 0.075, "Kotak = Q1 sampai Q3; kaki = batas 1,5 x IQR; tiap titik = satu Run (n = 30). "
             "Sumbu-y tiap panel berbeda.", ha="center", fontsize=8.5)
    fig.tight_layout(rect=(0, 0.1, 1, 0.97))
    simpan(fig, nama_file)

print("G1-G2 boxplot")
boxplot_operasi(READ, "Waktu baca (read) per format - boxplot dan sebaran data", "g1_boxplot_read.png")
boxplot_operasi(WRITE, "Waktu tulis (write) per format - boxplot dan sebaran data", "g2_boxplot_write.png")

# ---------------- G3: histogram ----------------
print("G3 histogram")
fig, axes = plt.subplots(2, 3, figsize=(12, 7))
for baris, daftar, nama_op in zip(axes, [READ, WRITE], ["Read", "Write"]):
    for ax, (fmt, kol, nama) in zip(baris, daftar):
        x = df[kol]
        tepi = np.histogram_bin_edges(x, bins=8)
        ax.hist(x, bins=tepi, color=WARNA[fmt], alpha=0.7, edgecolor="white")
        ax.axvline(x.mean(), color="black", lw=2, label="Mean")
        ax.axvline(x.median(), color="black", lw=2, ls="--", label="Median")
        ax.set_title(f"{nama} {nama_op} (skewness = {koma(stats.skew(x, bias=False))})", fontsize=10)
        ax.set_xlabel("Waktu (ms)")
        ax.set_ylabel("Frekuensi (jumlah Run)")
axes[0, 0].legend(frameon=False)
fig.suptitle("Histogram waktu eksekusi (n = 30 per panel, 8 kelas)", fontsize=12)
fig.tight_layout(rect=(0, 0, 1, 0.96))
simpan(fig, "g3_histogram.png")

# ---------------- G4: mean dengan error bar 95% CI ----------------
print("G4 mean dan CI 95%")
fig, axes = plt.subplots(1, 2, figsize=(12, 5.2))
tkrit = stats.t.ppf(0.975, df=29)
for ax, daftar, nama_op, ticks in zip(
        axes, [READ, WRITE], ["Read", "Write"],
        [[5, 10, 20, 50, 100, 200, 300], [30, 50, 100, 150, 200, 300]]):
    for i, (fmt, kol, nama) in enumerate(daftar):
        x = df[kol]
        m = x.mean()
        h = tkrit * x.std(ddof=1) / np.sqrt(len(x))
        ax.scatter(i + rng.uniform(-0.15, 0.15, len(x)), x, s=10, color=WARNA[fmt], alpha=0.35, zorder=2)
        ax.errorbar(i, m, yerr=h, fmt="o", color="black", ecolor="black",
                    capsize=6, markersize=7, markerfacecolor=WARNA[fmt], zorder=4)
        ax.annotate(f"mean {koma(m)}\nCI95 [{koma(m - h)} ; {koma(m + h)}]", (i, m),
                    xytext=(14, 0), textcoords="offset points", fontsize=8.5, va="center")
    ax.set_yscale("log")
    ax.set_yticks(ticks)
    ax.yaxis.set_major_formatter(ScalarFormatter())
    ax.yaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    ax.set_xticks(range(3))
    ax.set_xticklabels([d[2] for d in daftar])
    ax.set_xlim(-0.5, 2.9)
    ax.set_ylabel("Waktu (ms), skala logaritmik")
    ax.set_title(f"Rata-rata waktu {nama_op}")
fig.suptitle("Rata-rata dengan error bar 95% Confidence Interval (titik pucat = data tiap Run)", fontsize=12)
fig.text(0.5, 0.005, "Sumbu-y berskala log agar ketiga format terbaca sekaligus. CI = mean +/- t(0,975; df=29) x SD/sqrt(n).",
         ha="center", fontsize=8.5)
fig.tight_layout(rect=(0, 0.03, 1, 0.96))
simpan(fig, "g4_mean_ci95.png")

# ---------------- G5: nilai per Run ----------------
print("G5 nilai per Run")
fig, axes = plt.subplots(2, 3, figsize=(12.5, 7))
for baris, daftar, nama_op in zip(axes, [READ, WRITE], ["Read", "Write"]):
    for ax, (fmt, kol, nama) in zip(baris, daftar):
        x = df[kol]
        out = outlier(x)
        rho = stats.spearmanr(df["Run"], x).statistic
        ax.plot(df["Run"], x, color=WARNA[fmt], lw=1, marker="o", ms=4)
        ax.scatter(df["Run"][out], x[out], s=40, color=MERAH, edgecolor="black", linewidth=0.5, zorder=4)
        ax.axhline(x.mean(), color="black", lw=1, ls="--")
        k = np.polyfit(df["Run"], x, 1)
        ax.plot(df["Run"], np.polyval(k, df["Run"]), color="gray", lw=1.5, alpha=0.8)
        ax.set_title(f"{nama} {nama_op} (rho Spearman = {koma(rho)})", fontsize=10)
        ax.set_xlabel("Nomor Run")
        ax.set_ylabel("Waktu (ms)")
fig.suptitle("Nilai per Run (garis putus-putus = mean; garis abu-abu = garis tren linear sebagai ilustrasi; titik merah = outlier)", fontsize=11)
fig.tight_layout(rect=(0, 0, 1, 0.96))
simpan(fig, "g5_nilai_per_run.png")

# ---------------- G6: Q-Q plot ----------------
print("G6 Q-Q plot")
d_read = df["CSV_Read_ms"] - df["Parquet_Read_ms"]
d_write = df["CSV_Write_ms"] - df["Parquet_Write_ms"]
panel = [
    [(READ[0][2] + " Read", df["CSV_Read_ms"], WARNA["CSV"]),
     (READ[1][2] + " Read", df["Parquet_Read_ms"], WARNA["Parquet"]),
     (READ[2][2] + " Read", df["JSON_Read_ms"], WARNA["JSON"]),
     ("Selisih Read (CSV - Parquet)", d_read, "gray")],
    [(WRITE[0][2] + " Write", df["CSV_Write_ms"], WARNA["CSV"]),
     (WRITE[1][2] + " Write", df["Parquet_Write_ms"], WARNA["Parquet"]),
     (WRITE[2][2] + " Write", df["JSON_Write_ms"], WARNA["JSON"]),
     ("Selisih Write (CSV - Parquet)", d_write, "gray")],
]
fig, axes = plt.subplots(2, 4, figsize=(14, 7))
for baris, daftar in zip(axes, panel):
    for ax, (nama, x, warna) in zip(baris, daftar):
        stats.probplot(x, dist="norm", plot=ax)
        ax.get_lines()[0].set(marker="o", markersize=4, color=warna, linestyle="none")
        ax.get_lines()[1].set(color="black", lw=1)
        ax.set_title(nama, fontsize=10)
        ax.set_xlabel("Kuantil teoretis (normal)")
        ax.set_ylabel("Nilai teramati (ms)")
fig.suptitle("Q-Q plot terhadap distribusi normal (titik mengikuti garis = mendekati normal; ujung melengkung = ekor panjang)", fontsize=11)
fig.tight_layout(rect=(0, 0, 1, 0.96))
simpan(fig, "g6_qqplot.png")

# ---------------- G7: ukuran file ----------------
print("G7 ukuran file")
uk = uk.set_index("Format").loc[["CSV", "JSON", "Parquet"]].reset_index()
fig, ax = plt.subplots(figsize=(6.5, 4.5))
batang = ax.bar(uk["Format"], uk["Ukuran_MB"], color=[WARNA[f] for f in uk["Format"]], alpha=0.85)
csv_mb = float(uk.loc[uk["Format"] == "CSV", "Ukuran_MB"].iloc[0])
for b, v in zip(batang, uk["Ukuran_MB"]):
    ax.text(b.get_x() + b.get_width() / 2, v + 0.25, f"{koma(v)} MB\n({koma(v / csv_mb)} x CSV)",
            ha="center", fontsize=9)
ax.set_ylabel("Ukuran file (MB)")
ax.set_ylim(0, uk["Ukuran_MB"].max() * 1.25)
ax.set_title("Ukuran file untuk dataset yang sama")
fig.tight_layout()
simpan(fig, "g7_ukuran_file.png")

print("SELESAI. Buka folder grafik untuk melihat 7 gambar.")