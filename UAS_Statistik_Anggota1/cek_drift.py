"""
cek_drift.py
Memeriksa apakah waktu cenderung naik/turun seiring nomor Run (hanya membaca).
"""
import pandas as pd

df = pd.read_csv("results/hasil_benchmark.csv")
kolom = df.columns[1:]

df["Kelompok"] = pd.cut(df["Run"], bins=[0, 10, 20, 30],
                        labels=["Run 1-10", "Run 11-20", "Run 21-30"])

print("Rata-rata (ms) per kelompok putaran:")
print(df.groupby("Kelompok", observed=True)[list(kolom)].mean().round(2).T)

print("\nKorelasi Spearman antara nomor Run dan waktu (mendekati 0 = tidak ada tren):")
peringkat = df[["Run"] + list(kolom)].rank()
print(peringkat[list(kolom)].corrwith(peringkat["Run"]).round(2))