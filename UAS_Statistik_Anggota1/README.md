# Benchmark Serialisasi Data: JSON vs CSV vs Parquet (Topik 10)
Anggota 1 (System dan Benchmarking Engineer)

## File yang dipakai untuk analisis
| File | Isi |
|---|---|
| results/hasil_benchmark.csv | DATA FINAL: 30 baris, 5 kolom waktu (ms), format sama dengan template dosen |
| results/hasil_benchmark_ekstra.csv | Waktu tulis JSON (tambahan, di luar template dosen) |
| results/ukuran_file.csv | Ukuran file tiap format (MB) |
| results/spesifikasi_sistem.txt | Spesifikasi hardware dan software |
| DOKUMENTASI_PROSEDUR.md | Prosedur, kontrol kondisi, riwayat run, keterbatasan |

## File pendukung (bukan data final)
- results/hasil_FINAL_BACKUP.csv : salinan data final (identik dengan hasil_benchmark.csv)
- results/uji_coba.csv : hanya uji skrip 5 putaran, JANGAN dianalisis

## Catatan untuk Anggota 2 dan 3
- Data berpasangan: tiap baris (Run) berisi semua format yang diukur pada putaran yang sama.
- Data mentah JANGAN diedit. Keputusan pencilan (outlier) ada di Anggota 2.
- Lonjakan tunggal: Parquet Read pada Run 30 bernilai 12,60 ms (median 7,98 ms).
- JSON Read menunjukkan tren turun kecil (korelasi Spearman -0,61, sekitar 2,4%).
  Kolom lain tidak menunjukkan tren berarti. Bahas di keterbatasan.
- Waktu tulis JSON ada di file _ekstra dan di luar template dosen.

## Cara menjalankan ulang
Jalankan perintah berikut berurutan di Command Prompt:

    python -m venv venv
    venv\Scripts\activate.bat
    python -m pip install -r requirements.txt
    python simpan_format.py
    python benchmark.py --runs 30 --warmup 3 --cooldown 3 --output results/hasil_baru.csv

Selalu pakai nama --output yang baru agar data final tidak tertimpa.