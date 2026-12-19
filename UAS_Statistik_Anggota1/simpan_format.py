"""
simpan_format.py
Menyimpan dataset ke CSV, JSON, dan Parquet, lalu memverifikasi (round-trip)
dan mencatat ukuran file.
"""
import os

import pandas as pd
from pandas.testing import assert_frame_equal

from buat_dataset import buat_dataset

# Pengaturan format (dikunci, jangan diubah selama eksperimen)
PATH_CSV = "data/dataset.csv"
PATH_JSON = "data/dataset.json"
PATH_PARQUET = "data/dataset.parquet"


def tulis_csv(df, path=PATH_CSV):
    df.to_csv(path, index=False)


def tulis_json(df, path=PATH_JSON):
    df.to_json(path, orient="records")


def tulis_parquet(df, path=PATH_PARQUET):
    df.to_parquet(path, engine="pyarrow", index=False)


def baca_csv(path=PATH_CSV):
    return pd.read_csv(path)


def baca_json(path=PATH_JSON):
    return pd.read_json(path, orient="records")


def baca_parquet(path=PATH_PARQUET):
    return pd.read_parquet(path, engine="pyarrow")


if __name__ == "__main__":
    os.makedirs("data", exist_ok=True)
    os.makedirs("results", exist_ok=True)

    df = buat_dataset()
    tulis_csv(df)
    tulis_json(df)
    tulis_parquet(df)

    daftar = [
        ("CSV", PATH_CSV, baca_csv),
        ("JSON", PATH_JSON, baca_json),
        ("Parquet", PATH_PARQUET, baca_parquet),
    ]

    ringkasan = []
    for nama, path, fungsi_baca in daftar:
        ukuran_mb = os.path.getsize(path) / (1024 * 1024)
        hasil = fungsi_baca(path)
        try:
            assert_frame_equal(df, hasil, check_dtype=False)
            status = "SAMA"
        except AssertionError as e:
            status = "BEDA -> " + str(e)[:200]
        print(f"{nama:8s} | ukuran: {ukuran_mb:8.2f} MB | bentuk: {hasil.shape} | isi vs asli: {status}")
        ringkasan.append({"Format": nama, "Ukuran_MB": round(ukuran_mb, 2)})

    pd.DataFrame(ringkasan).to_csv("results/ukuran_file.csv", index=False)
    print("\n>>> Ukuran file tersimpan di results/ukuran_file.csv")