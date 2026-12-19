"""
buat_dataset.py
Membuat dataset tabular sintetis 100.000 baris x 10 kolom.
Seed tetap (42) agar dataset selalu identik dan eksperimen dapat direplikasi.
"""
import numpy as np
import pandas as pd

JUMLAH_BARIS = 100_000
SEED = 42


def buat_dataset(n=JUMLAH_BARIS, seed=SEED):
    rng = np.random.default_rng(seed)

    df = pd.DataFrame({
        "id": np.arange(1, n + 1),                                   # int
        "usia": rng.integers(17, 66, size=n),                        # int
        "gaji": rng.normal(6_000_000, 1_500_000, size=n).round(2),   # float
        "skor_ujian": rng.uniform(0, 100, size=n).round(2),          # float
        "suhu": rng.normal(30, 3, size=n).round(2),                  # float
        "saldo": rng.exponential(2_000_000, size=n).round(2),        # float
        "jumlah_transaksi": rng.poisson(12, size=n),                 # int
        "kategori": rng.choice(["A", "B", "C", "D", "E"], size=n),   # teks
        "kota": rng.choice(
            ["Pekanbaru", "Dumai", "Siak", "Kampar", "Bengkalis",
             "Rokan Hulu", "Kuantan Singingi", "Pelalawan"], size=n), # teks
        "aktif": rng.choice([True, False], size=n),                  # boolean
    })
    return df


if __name__ == "__main__":
    df = buat_dataset()
    print("Bentuk (baris, kolom):", df.shape)
    print("\nTipe data tiap kolom:")
    print(df.dtypes)
    print("\n5 baris pertama:")
    print(df.head())
    print("\nJumlah nilai kosong (NaN):", int(df.isna().sum().sum()))
    print("Penggunaan memori: %.2f MB" % (df.memory_usage(deep=True).sum() / 1e6))
    print("\nBukti reproducible (dibuat 2x, hasil harus sama):",
          buat_dataset().equals(buat_dataset()))