"""
Tahap 2 - Pemeriksaan data mentah (HANYA MEMBACA, tidak mengubah apa pun).
Hasil dicetak ke layar dan disimpan ke hasil/02_hasil_pemeriksaan.txt
"""
from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parent.parent
MENTAH = BASE / "data_mentah"
HASIL = BASE / "hasil"
HASIL.mkdir(exist_ok=True)

KOLOM_HARAPAN = ["Run", "CSV_Read_ms", "Parquet_Read_ms",
                 "JSON_Read_ms", "CSV_Write_ms", "Parquet_Write_ms"]
KOLOM_WAKTU = KOLOM_HARAPAN[1:]

baris_log = []
def cetak(teks=""):
    print(teks)
    baris_log.append(str(teks))

# ---------- A. Data utama ----------
cetak("=== A. DATA UTAMA: hasil_benchmark.csv ===")
df = pd.read_csv(MENTAH / "hasil_benchmark.csv")

cetak(f"Bentuk (baris, kolom)  : {df.shape}")
cetak(f"Nama kolom             : {list(df.columns)}")
cetak(f"Kolom sesuai template  : {list(df.columns) == KOLOM_HARAPAN}")
cetak("")
cetak("Tipe data tiap kolom:")
cetak(df.dtypes.to_string())
cetak("")
cetak("Jumlah sel kosong per kolom:")
cetak(df.isna().sum().to_string())
cetak("")
cetak(f"Run berurutan 1..30    : {df['Run'].tolist() == list(range(1, 31))}")
cetak(f"Ada Run ganda          : {df['Run'].duplicated().any()}")
cetak(f"Ada baris ganda penuh  : {df.duplicated().any()}")
cetak(f"Semua nilai waktu > 0  : {bool((df[KOLOM_WAKTU] > 0).all().all())}")
cetak("")
cetak("Rentang kasar (min dan max) tiap kolom, hanya untuk cek satuan masuk akal:")
cetak(df[KOLOM_WAKTU].agg(["min", "max"]).round(2).to_string())

# ---------- B. Data tambahan JSON Write ----------
cetak("")
cetak("=== B. DATA TAMBAHAN: hasil_benchmark_ekstra.csv ===")
ek = pd.read_csv(MENTAH / "hasil_benchmark_ekstra.csv")
cetak(f"Bentuk (baris, kolom)  : {ek.shape}")
cetak(f"Nama kolom             : {list(ek.columns)}")
cetak(f"Jumlah sel kosong      : {int(ek.isna().sum().sum())}")
cetak(f"Run sama dengan data utama: {ek['Run'].tolist() == df['Run'].tolist()}")
cetak(f"Min dan max JSON_Write_ms : {ek['JSON_Write_ms'].min():.2f} dan {ek['JSON_Write_ms'].max():.2f}")

# ---------- C. Ukuran file ----------
cetak("")
cetak("=== C. UKURAN FILE: ukuran_file.csv ===")
uk = pd.read_csv(MENTAH / "ukuran_file.csv")
cetak(uk.to_string(index=False))

# ---------- Simpan log ----------
(HASIL / "02_hasil_pemeriksaan.txt").write_text("\n".join(baris_log), encoding="utf-8")
cetak("")
cetak("Log tersimpan di: hasil/02_hasil_pemeriksaan.txt")