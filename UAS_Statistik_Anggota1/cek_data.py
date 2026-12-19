"""
cek_data.py
Pemeriksaan kualitas data mentah hasil benchmark (hanya membaca, tidak mengubah).
"""
import pandas as pd

PATH = "results/hasil_benchmark.csv"
KOLOM_TEMPLATE = ["Run", "CSV_Read_ms", "Parquet_Read_ms", "JSON_Read_ms",
                  "CSV_Write_ms", "Parquet_Write_ms"]

df = pd.read_csv(PATH)

print("Bentuk (baris, kolom):", df.shape)
print("Kolom sesuai template dosen:", list(df.columns) == KOLOM_TEMPLATE)
print("Jumlah sel kosong:", int(df.isna().sum().sum()))
print("Run berurutan 1-30:", df["Run"].tolist() == list(range(1, 31)))
print("Semua nilai waktu > 0:", bool((df.drop(columns="Run") > 0).all().all()))

print("\nRingkasan (ms):")
print(df.drop(columns="Run").describe().round(2).T[["min", "50%", "mean", "std", "max"]])

print("\nRasio max/median per kolom (di atas ~2 = ada lonjakan, hanya dilaporkan):")
print((df.drop(columns="Run").max() / df.drop(columns="Run").median()).round(2))

print("\nTiga nilai terbesar tiap kolom beserta nomor Run-nya:")
for kolom in df.columns[1:]:
    print(kolom, "->", df.nlargest(3, kolom)[["Run", kolom]].values.tolist())

print("\n5 baris pertama:")
print(df.head())