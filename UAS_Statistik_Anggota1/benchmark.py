"""
benchmark.py
Benchmark waktu baca/tulis CSV vs JSON vs Parquet.

Contoh pemakaian:
  Uji coba : python benchmark.py --runs 5  --warmup 1 --output results/uji_coba.csv
  Penuh    : python benchmark.py --runs 30 --warmup 3 --cooldown 3 --output results/hasil_benchmark.csv
"""
import argparse
import gc
import os
import random
import time

import pandas as pd

from buat_dataset import buat_dataset
from simpan_format import (
    tulis_csv, tulis_json, tulis_parquet,
    baca_csv, baca_json, baca_parquet,
    PATH_CSV, PATH_JSON, PATH_PARQUET,
)

SEED_URUTAN = 123  # seed untuk mengacak urutan pengukuran (tetap agar replikasi)

# File khusus untuk pengujian tulis (agar dataset asli tidak tertimpa)
TULIS_CSV = "data/bench_tulis.csv"
TULIS_JSON = "data/bench_tulis.json"
TULIS_PARQUET = "data/bench_tulis.parquet"

KOLOM_UTAMA = ["Run", "CSV_Read_ms", "Parquet_Read_ms", "JSON_Read_ms",
               "CSV_Write_ms", "Parquet_Write_ms"]


def ukur_ms(fungsi, *args):
    """Mengukur durasi satu pemanggilan fungsi dalam milidetik."""
    gc.collect()
    mulai = time.perf_counter()
    fungsi(*args)
    selesai = time.perf_counter()
    return (selesai - mulai) * 1000


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--runs", type=int, default=30)
    parser.add_argument("--warmup", type=int, default=3)
    parser.add_argument("--output", type=str, default="results/hasil_benchmark.csv")
    parser.add_argument("--cooldown", type=float, default=0.0,
                        help="jeda (detik) antar putaran, tidak ikut diukur")
    args = parser.parse_args()

    os.makedirs("data", exist_ok=True)
    os.makedirs("results", exist_ok=True)

    df = buat_dataset()  # dataset yang sama untuk semua pengukuran

    # Daftar operasi: nama kolom -> (fungsi, argumen)
    operasi = {
        "CSV_Read_ms":       (baca_csv, PATH_CSV),
        "Parquet_Read_ms":   (baca_parquet, PATH_PARQUET),
        "JSON_Read_ms":      (baca_json, PATH_JSON),
        "CSV_Write_ms":      (tulis_csv, df, TULIS_CSV),
        "Parquet_Write_ms":  (tulis_parquet, df, TULIS_PARQUET),
        "JSON_Write_ms":     (tulis_json, df, TULIS_JSON),
    }

    # --- Fase warm-up (tidak dicatat) ---
    print(f"Warm-up: {args.warmup} putaran (tidak dicatat)...")
    for _ in range(args.warmup):
        for nama, (fungsi, *arg) in operasi.items():
            fungsi(*arg)

    # --- Fase pengukuran ---
    rng = random.Random(SEED_URUTAN)
    baris = []
    for run in range(1, args.runs + 1):
        urutan = list(operasi.keys())
        rng.shuffle(urutan)  # urutan diacak tiap putaran
        catatan = {"Run": run}
        for nama in urutan:
            fungsi, *arg = operasi[nama]
            catatan[nama] = round(ukur_ms(fungsi, *arg), 2)
        baris.append(catatan)
        print(f"Run {run:2d}/{args.runs} selesai")
        if args.cooldown > 0:
            time.sleep(args.cooldown)  # jeda pendingin, tidak ikut diukur

    hasil = pd.DataFrame(baris)

    # File utama: 5 kolom sesuai template dosen
    hasil[KOLOM_UTAMA].to_csv(args.output, index=False)

    # File ekstra: waktu tulis JSON (di luar template dosen)
    path_ekstra = args.output.replace(".csv", "_ekstra.csv")
    hasil[["Run", "JSON_Write_ms"]].to_csv(path_ekstra, index=False)

    print(f"\n>>> Hasil utama  : {args.output}")
    print(f">>> Hasil ekstra : {path_ekstra}")
    print("\nRata-rata sementara (ms):")
    print(hasil.drop(columns="Run").mean().round(2).to_string())


if __name__ == "__main__":
    main()