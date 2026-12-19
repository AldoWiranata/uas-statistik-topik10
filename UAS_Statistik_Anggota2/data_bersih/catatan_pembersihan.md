# Catatan Pembersihan Data - Topik 10 (JSON vs CSV vs Parquet)
Peran: Anggota 2 (Data Management dan Descriptive Analyst)
Dibuat: 2026-12-07 22:38
Lingkungan pengolahan: Python 3.13.7, pandas 3.1.2

## 1. Sumber data
| File | SHA-256 | Peran |
|---|---|---|
| data_mentah/hasil_benchmark.csv | 2ae7d1014d5c7f45a48bd1cb62a10ab76b13457f5f47108242d53e82be7e384e | Data utama (30 baris, 6 kolom, ms) |
| data_mentah/hasil_benchmark_ekstra.csv | 2ccccc94b442ad4783a0df2e4b7c26a2c97360b14cf6a3b0a0e6c967f93ca17c | Tambahan: JSON_Write_ms (di luar template dosen) |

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
