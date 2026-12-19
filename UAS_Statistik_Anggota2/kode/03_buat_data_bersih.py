"""
Tahap 3 - Membuat dataset bersih (SALINAN) dan catatan pembersihan.
Data mentah di data_mentah/ hanya dibaca, tidak pernah ditulis.
Keluaran:
  data_bersih/data_bersih.csv            (6 kolom, sama dengan template dosen)
  data_bersih/data_bersih_lengkap.csv    (7 kolom, + JSON_Write_ms dari file tambahan)
  data_bersih/catatan_pembersihan.md     (keputusan + alasan)
"""
from pathlib import Path
import hashlib
import platform
from datetime import datetime
import pandas as pd

BASE = Path(__file__).resolve().parent.parent
MENTAH = BASE / "data_mentah"
BERSIH = BASE / "data_bersih"
BERSIH.mkdir(exist_ok=True)

KOLOM_HARAPAN = ["Run", "CSV_Read_ms", "Parquet_Read_ms",
                 "JSON_Read_ms", "CSV_Write_ms", "Parquet_Write_ms"]

# Sidik jari (SHA-256) yang dicatat di Tahap 1
HASH_HARAPAN = {
    "hasil_benchmark.csv":
        "2ae7d1014d5c7f45a48bd1cb62a10ab76b13457f5f47108242d53e82be7e384e",
    "hasil_benchmark_ekstra.csv":
        "2ccccc94b442ad4783a0df2e4b7c26a2c97360b14cf6a3b0a0e6c967f93ca17c",
}

def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

# ---------- 1. Pastikan data mentah belum berubah ----------
print("1. Cek sidik jari data mentah")
for nama, harapan in HASH_HARAPAN.items():
    cocok = sha256(MENTAH / nama) == harapan
    print(f"   {nama}: {'COCOK' if cocok else 'TIDAK COCOK'}")
    if not cocok:
        raise SystemExit("BERHENTI: data mentah berbeda dari yang dicatat di Tahap 1.")

# ---------- 2. Baca data mentah ----------
utama = pd.read_csv(MENTAH / "hasil_benchmark.csv")
ekstra = pd.read_csv(MENTAH / "hasil_benchmark_ekstra.csv")

# ---------- 3. Pemeriksaan syarat sebelum menyalin ----------
print("2. Cek syarat data")
syarat = {
    "30 baris": len(utama) == 30,
    "kolom sesuai template": list(utama.columns) == KOLOM_HARAPAN,
    "tidak ada sel kosong": int(utama.isna().sum().sum()) == 0,
    "Run 1..30 berurutan": utama["Run"].tolist() == list(range(1, 31)),
    "semua waktu > 0": bool((utama[KOLOM_HARAPAN[1:]] > 0).all().all()),
    "Run data tambahan sama": ekstra["Run"].tolist() == utama["Run"].tolist(),
}
for k, v in syarat.items():
    print(f"   {k}: {'OK' if v else 'GAGAL'}")
if not all(syarat.values()):
    raise SystemExit("BERHENTI: ada syarat yang gagal, jangan lanjut.")

# ---------- 4. Buat salinan bersih ----------
# Tidak ada baris dihapus, tidak ada nilai diubah (lihat catatan_pembersihan.md)
bersih = utama.copy()
lengkap = utama.merge(ekstra, on="Run", how="left", validate="one_to_one")

bersih.to_csv(BERSIH / "data_bersih.csv", index=False)
lengkap.to_csv(BERSIH / "data_bersih_lengkap.csv", index=False)

# ---------- 5. Verifikasi: baca ulang dan bandingkan dengan mentah ----------
print("3. Verifikasi salinan")
cek1 = pd.read_csv(BERSIH / "data_bersih.csv")
cek2 = pd.read_csv(BERSIH / "data_bersih_lengkap.csv")
v1 = cek1.equals(utama)
v2 = cek2[KOLOM_HARAPAN].equals(utama) and cek2["JSON_Write_ms"].equals(ekstra["JSON_Write_ms"])
print(f"   data_bersih.csv sama persis dengan mentah        : {v1}")
print(f"   data_bersih_lengkap.csv (6 kolom + JSON_Write_ms) : {v2}")
print(f"   bentuk data_bersih.csv: {cek1.shape}, data_bersih_lengkap.csv: {cek2.shape}")
if not (v1 and v2):
    raise SystemExit("BERHENTI: salinan tidak sama dengan mentah.")

# ---------- 6. Tulis catatan pembersihan ----------
catatan = f"""# Catatan Pembersihan Data - Topik 10 (JSON vs CSV vs Parquet)
Peran: Anggota 2 (Data Management dan Descriptive Analyst)
Dibuat: {datetime.now().strftime('%Y-%m-%d %H:%M')}
Lingkungan pengolahan: Python {platform.python_version()}, pandas {pd.__version__}

## 1. Sumber data
| File | SHA-256 | Peran |
|---|---|---|
| data_mentah/hasil_benchmark.csv | {HASH_HARAPAN['hasil_benchmark.csv']} | Data utama (30 baris, 6 kolom, ms) |
| data_mentah/hasil_benchmark_ekstra.csv | {HASH_HARAPAN['hasil_benchmark_ekstra.csv']} | Tambahan: JSON_Write_ms (di luar template dosen) |

Data mentah dikunci read-only dan tidak diubah. Sidik jari dicek ulang sebelum
salinan dibuat (cocok).
Sheet Data_Mentah pada file Excel dosen adalah DATA CONTOH dan TIDAK dipakai.

## 2. Hasil pemeriksaan kualitas
- 30 baris, kolom sesuai template dosen
- Tidak ada sel kosong
- Run berurutan 1-30, tidak ada Run ganda, tidak ada baris ganda
- Semua nilai waktu > 0
- Nomor Run pada file tambahan sama dengan data utama

## 3. Keputusan dan alasan
| No | Keputusan | Alasan |
|---|---|---|
| 1 | Tidak ada baris yang dihapus | Semua baris lengkap dan valid; desain berpasangan (satu baris = satu putaran) harus utuh |
| 2 | Tidak ada nilai yang diubah, dibulatkan, atau diisi | Tidak ada nilai kosong atau tidak valid yang perlu diperbaiki |
| 3 | Lonjakan Parquet Read Run 30 (12,60 ms) DIPERTAHANKAN | Nilai valid secara fisik dan satuan sama; tidak ada catatan kesalahan pengukuran dari Anggota 1; menghapus data karena hasilnya tampak janggal berarti memilih data berdasarkan hasil. Ditandai sebagai outlier di Tahap 5 dan dibahas di keterbatasan. Keputusan akhir mengikuti hasil pemeriksaan Tahap 5. |
| 4 | Tren turun JSON Read DIPERTAHANKAN | Itu temuan Anggota 1 (korelasi Spearman -0,61); bukan kesalahan data. Dilaporkan sebagai keterbatasan. |
| 5 | JSON_Write_ms digabung hanya di data_bersih_lengkap.csv | Data tambahan di luar template; file data_bersih.csv tetap 6 kolom sesuai template dosen |
| 6 | Data uji coba (uji_coba*.csv) tidak dipakai | Hanya untuk menguji skrip (catatan Anggota 1) |

## 4. Luaran
- data_bersih/data_bersih.csv (30 baris x 6 kolom)
- data_bersih/data_bersih_lengkap.csv (30 baris x 7 kolom)
- Verifikasi: kedua salinan dibaca ulang dan dibandingkan dengan data mentah, hasilnya sama.
"""
(BERSIH / "catatan_pembersihan.md").write_text(catatan, encoding="utf-8")
print("4. Catatan tersimpan: data_bersih/catatan_pembersihan.md")
print("SELESAI.")