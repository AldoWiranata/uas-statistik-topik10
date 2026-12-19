"""
Tahap 4 - Statistik deskriptif.
Membaca data_bersih/data_bersih_lengkap.csv (HANYA MEMBACA).
Keluaran:
  hasil/statistik_deskriptif.csv
  hasil/04_hasil_statistik.txt
"""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats

BASE = Path(__file__).resolve().parent.parent
BERSIH = BASE / "data_bersih"
HASIL = BASE / "hasil"
HASIL.mkdir(exist_ok=True)

KOLOM = ["CSV_Read_ms", "Parquet_Read_ms", "JSON_Read_ms",
         "CSV_Write_ms", "Parquet_Write_ms", "JSON_Write_ms"]

df = pd.read_csv(BERSIH / "data_bersih_lengkap.csv")
assert len(df) == 30, "Jumlah baris harus 30"

def ringkas(x):
    n = x.count()
    mean = x.mean()
    sd = x.std(ddof=1)                    # SD sampel (pembagi n-1)
    var = x.var(ddof=1)                   # varians sampel
    q1, med, q3 = x.quantile([0.25, 0.5, 0.75])   # interpolasi linier (sama dgn QUARTILE.INC Excel)
    se = sd / np.sqrt(n)                  # standard error rata-rata
    t_kritis = stats.t.ppf(0.975, df=n - 1)       # nilai t untuk CI 95% (dua sisi)
    return {
        "n": n,
        "Mean": mean,
        "Median": med,
        "SD": sd,
        "Varians": var,
        "Minimum": x.min(),
        "Q1": q1,
        "Q3": q3,
        "Maksimum": x.max(),
        "IQR": q3 - q1,
        "Skewness": stats.skew(x, bias=False),        # sama dgn SKEW() Excel
        "Koef. Variasi (%)": sd / mean * 100,
        "Standard Error": se,
        "CI95 Batas Bawah": mean - t_kritis * se,
        "CI95 Batas Atas": mean + t_kritis * se,
    }

tabel = pd.DataFrame({k: ringkas(df[k]) for k in KOLOM})
tabel_bulat = tabel.round(4).astype(object)
tabel_bulat.loc["n"] = tabel.loc["n"].astype(int)   # n ditampilkan sebagai bilangan bulat
tabel_bulat.to_csv(HASIL / "statistik_deskriptif.csv", index_label="Statistik")

# Cek silang CI dengan fungsi bawaan scipy (harus sama)
cek = []
for k in KOLOM:
    lo, hi = stats.t.interval(0.95, df=29, loc=df[k].mean(), scale=stats.sem(df[k]))
    cek.append(np.isclose(lo, tabel.loc["CI95 Batas Bawah", k]) and
               np.isclose(hi, tabel.loc["CI95 Batas Atas", k]))

pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 20)
teks = []
teks.append("STATISTIK DESKRIPTIF (satuan: milidetik, n = 30 per kolom)")
teks.append("Catatan: JSON_Write_ms = data tambahan di luar template dosen.")
teks.append("")
teks.append(tabel_bulat.to_string())
teks.append("")
teks.append("Rumus: SD dan varians sampel (n-1); kuartil interpolasi linier;")
teks.append("skewness terkoreksi (sama dgn SKEW Excel); CI95 = mean +/- t(0,975; df=29) x SD/sqrt(n).")
teks.append(f"Cek silang CI dengan scipy.stats.t.interval: {'COCOK semua kolom' if all(cek) else 'ADA YANG TIDAK COCOK'}")
hasil = "\n".join(teks)
print(hasil)
(HASIL / "04_hasil_statistik.txt").write_text(hasil, encoding="utf-8")
print("")
print("Tersimpan: hasil/statistik_deskriptif.csv dan hasil/04_hasil_statistik.txt")