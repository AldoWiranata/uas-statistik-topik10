"""
Tahap 5 - Deteksi outlier (hanya MENANDAI, tidak menghapus apa pun).
Aturan: Tukey IQR  -> outlier jika nilai < Q1 - 1,5 x IQR  atau  > Q3 + 1,5 x IQR
Membaca data_bersih/data_bersih_lengkap.csv (HANYA MEMBACA).
Keluaran:
  hasil/outlier_log.csv
  hasil/sensitivitas_outlier.csv
  hasil/05_hasil_outlier.txt
"""
from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parent.parent
BERSIH = BASE / "data_bersih"
HASIL = BASE / "hasil"
HASIL.mkdir(exist_ok=True)

KOLOM = ["CSV_Read_ms", "Parquet_Read_ms", "JSON_Read_ms",
         "CSV_Write_ms", "Parquet_Write_ms", "JSON_Write_ms"]
FAKTOR = 1.5

df = pd.read_csv(BERSIH / "data_bersih_lengkap.csv")
assert len(df) == 30

teks = []
def cetak(s=""):
    print(s)
    teks.append(str(s))

cetak("DETEKSI OUTLIER - aturan Tukey IQR (faktor 1,5). Tidak ada data yang dihapus.")
cetak("")

log, sens = [], []
tanda = pd.DataFrame({"Run": df["Run"]})

cetak("A. Batas outlier per kolom")
cetak(f"{'Kolom':<18}{'Q1':>10}{'Q3':>10}{'IQR':>9}{'Batas Bawah':>13}{'Batas Atas':>12}{'Jml Outlier':>13}")
for k in KOLOM:
    x = df[k]
    q1, q3 = x.quantile(0.25), x.quantile(0.75)
    iqr = q3 - q1
    bawah, atas = round(q1 - FAKTOR * iqr, 4), round(q3 + FAKTOR * iqr, 4)
    mask = (x < bawah) | (x > atas)
    tanda[k] = mask
    cetak(f"{k:<18}{q1:>10.4f}{q3:>10.4f}{iqr:>9.4f}{bawah:>13.4f}{atas:>12.4f}{int(mask.sum()):>13}")

    for i in df.index[mask]:
        log.append({
            "Variabel": k, "Run": int(df.loc[i, "Run"]), "Nilai_ms": x[i],
            "Batas_Bawah": bawah, "Batas_Atas": atas,
            "Arah": "atas" if x[i] > atas else "bawah",
            "Selisih_dari_batas_ms": round(x[i] - atas if x[i] > atas else bawah - x[i], 4),
            "Selisih_dari_median_ms": round(x[i] - x.median(), 4),
        })

    # Sensitivitas: ringkasan dengan dan tanpa outlier (hanya untuk dokumentasi)
    y = x[~mask]
    sens.append({
        "Variabel": k, "n_semua": len(x), "n_tanpa_outlier": len(y),
        "Mean_semua": round(x.mean(), 4), "Mean_tanpa": round(y.mean(), 4),
        "Median_semua": round(x.median(), 4), "Median_tanpa": round(y.median(), 4),
        "SD_semua": round(x.std(ddof=1), 4), "SD_tanpa": round(y.std(ddof=1), 4),
    })

log_df = pd.DataFrame(log)
sens_df = pd.DataFrame(sens)

cetak("")
cetak("B. Daftar outlier")
if log_df.empty:
    cetak("Tidak ada outlier.")
else:
    cetak(log_df.to_string(index=False))
log_df.to_csv(HASIL / "outlier_log.csv", index=False)

cetak("")
total = len(df) * len(KOLOM)
cetak(f"Total titik ditandai outlier: {len(log_df)} dari {total} data ({len(log_df)/total*100:.1f}%)")

cetak("")
cetak("C. Apakah outlier terjadi pada Run yang sama (kolom berbeda)?")
per_run = tanda[KOLOM].sum(axis=1)
ganda = tanda.loc[per_run >= 2, ["Run"]].assign(Jumlah_kolom_outlier=per_run[per_run >= 2])
cetak("Tidak ada Run dengan outlier di 2 kolom atau lebih." if ganda.empty else ganda.to_string(index=False))

cetak("")
cetak("D. Sensitivitas: ringkasan DENGAN dan TANPA outlier (data tetap utuh, hanya untuk perbandingan)")
cetak(sens_df.to_string(index=False))
sens_df.to_csv(HASIL / "sensitivitas_outlier.csv", index=False)

cetak("")
r = tanda.loc[tanda["Run"] == 30, "Parquet_Read_ms"].iloc[0]
cetak(f"E. Cek catatan Anggota 1: Parquet_Read_ms Run 30 = {df.loc[df['Run']==30,'Parquet_Read_ms'].iloc[0]} ms, ditandai outlier: {bool(r)}")

(HASIL / "05_hasil_outlier.txt").write_text("\n".join(teks), encoding="utf-8")
print("")
print("Tersimpan: hasil/outlier_log.csv, hasil/sensitivitas_outlier.csv, hasil/05_hasil_outlier.txt")