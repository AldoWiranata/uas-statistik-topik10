"""
Tahap 6 - Karakteristik distribusi (deskriptif saja, TIDAK ada uji hipotesis).
Membaca data_bersih/data_bersih_lengkap.csv (HANYA MEMBACA).
Keluaran:
  hasil/distribusi_karakteristik.csv
  hasil/selisih_berpasangan.csv
  hasil/tren_run.csv
  hasil/06_hasil_distribusi.txt
"""
from pathlib import Path
import pandas as pd
from scipy import stats

BASE = Path(__file__).resolve().parent.parent
BERSIH = BASE / "data_bersih"
HASIL = BASE / "hasil"
HASIL.mkdir(exist_ok=True)

KOLOM = ["CSV_Read_ms", "Parquet_Read_ms", "JSON_Read_ms",
         "CSV_Write_ms", "Parquet_Write_ms", "JSON_Write_ms"]

df = pd.read_csv(BERSIH / "data_bersih_lengkap.csv")
assert len(df) == 30

teks = []
def cetak(s=""):
    print(s)
    teks.append(str(s))

pd.set_option("display.width", 220)
pd.set_option("display.max_columns", 30)

def label_skew(s):
    a = abs(s)
    bentuk = "hampir simetris" if a < 0.5 else ("agak miring" if a < 1 else "miring jelas")
    if a >= 0.5:
        bentuk += " ke kanan" if s > 0 else " ke kiri"
    return bentuk

# ---------- A. Bentuk distribusi tiap kolom ----------
cetak("A. BENTUK DISTRIBUSI TIAP KOLOM")
baris = []
for k in KOLOM:
    x = df[k]
    sk = stats.skew(x, bias=False)
    ku = stats.kurtosis(x, fisher=True, bias=False)     # kurtosis berlebih (sama dgn KURT Excel)
    baris.append({
        "Variabel": k,
        "Skewness": round(sk, 4),
        "Kurtosis_berlebih": round(ku, 4),
        "(Mean-Median)/SD": round((x.mean() - x.median()) / x.std(ddof=1), 4),
        "Bentuk": label_skew(sk),
    })
A = pd.DataFrame(baris)
cetak(A.to_string(index=False))
A.to_csv(HASIL / "distribusi_karakteristik.csv", index=False)

# ---------- B. Selisih berpasangan (CSV - Parquet) ----------
cetak("")
cetak("B. SELISIH BERPASANGAN per Run: d = CSV - Parquet (deskriptif saja, bukan uji)")
pasangan = {
    "Read  (CSV_Read - Parquet_Read)": df["CSV_Read_ms"] - df["Parquet_Read_ms"],
    "Write (CSV_Write - Parquet_Write)": df["CSV_Write_ms"] - df["Parquet_Write_ms"],
}
asal = {"Read  (CSV_Read - Parquet_Read)": "CSV_Read_ms",
        "Write (CSV_Write - Parquet_Write)": "CSV_Write_ms"}
baris = []
for nama, d in pasangan.items():
    q1, q3 = d.quantile(0.25), d.quantile(0.75)
    iqr = q3 - q1
    n_out = int(((d < q1 - 1.5 * iqr) | (d > q3 + 1.5 * iqr)).sum())
    baris.append({
        "Selisih": nama, "n": int(d.count()),
        "Mean": round(d.mean(), 4), "Median": round(d.median(), 4),
        "SD": round(d.std(ddof=1), 4),
        "Min": round(d.min(), 4), "Maks": round(d.max(), 4),
        "Skewness": round(stats.skew(d, bias=False), 4),
        "Kurtosis_berlebih": round(stats.kurtosis(d, fisher=True, bias=False), 4),
        "Jml_outlier_IQR": n_out,
        "Mean_d_per_mean_CSV_%": round(d.mean() / df[asal[nama]].mean() * 100, 2),
        "Jml_Run_selisih_positif": int((d > 0).sum()),
    })
B = pd.DataFrame(baris)
cetak(B.T.to_string(header=False))
B.to_csv(HASIL / "selisih_berpasangan.csv", index=False)

# ---------- C. Tren menurut urutan Run ----------
cetak("")
cetak("C. TREN MENURUT URUTAN RUN (deskriptif; rho = korelasi Spearman antara Run dan nilai)")
baris = []
for k in KOLOM:
    rho = stats.spearmanr(df["Run"], df[k]).statistic
    m1 = df.loc[df["Run"] <= 15, k].mean()
    m2 = df.loc[df["Run"] >= 16, k].mean()
    baris.append({
        "Variabel": k, "rho_Spearman": round(rho, 4),
        "Mean_Run_1-15": round(m1, 4), "Mean_Run_16-30": round(m2, 4),
        "Perubahan_%": round((m2 - m1) / m1 * 100, 2),
    })
C = pd.DataFrame(baris)
cetak(C.to_string(index=False))
C.to_csv(HASIL / "tren_run.csv", index=False)

cetak("")
cetak("Catatan: tidak ada p-value atau keputusan uji di sini. Uji normalitas formal, Levene,")
cetak("dan uji hipotesis dikerjakan bersama/oleh Anggota 3.")

(HASIL / "06_hasil_distribusi.txt").write_text("\n".join(teks), encoding="utf-8")
print("")
print("Tersimpan: hasil/distribusi_karakteristik.csv, selisih_berpasangan.csv, tren_run.csv, 06_hasil_distribusi.txt")