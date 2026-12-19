# Dokumentasi Prosedur Pengujian: Topik 10 (JSON vs CSV vs Parquet)
Peran: Anggota 1 (System dan Benchmarking Engineer)

## 1. Tujuan
Mengukur waktu baca (read) CSV, Parquet, JSON dan waktu tulis (write) CSV, Parquet
pada dataset tabular 100.000 baris x 10 kolom, n = 30 pengulangan.
Waktu tulis JSON diukur sebagai data tambahan (file terpisah).

## 2. Lingkungan Uji
| Komponen | Spesifikasi |
|---|---|
| Perangkat | LENOVO 83LK |
| CPU | 12th Gen Intel Core i5-12450HX (8 core, 12 thread) |
| RAM | 11,73 GB (terbaca sistem) |
| Penyimpanan | WD PC SN5000S 512 GB (SSD) |
| OS | Windows 11 Home Single Language, build 26300 |
| Power plan | Balanced |
| Python | 3.13.7 |
| pandas / numpy / pyarrow | 3.1.2 / 2.5.5 / 26.0.1 |

Detail: results/spesifikasi_sistem.txt dan requirements.txt.

## 3. Dataset
- 100.000 baris x 10 kolom, dibuat oleh buat_dataset.py dengan seed 42.
- Kolom: id, usia, gaji, skor_ujian, suhu, saldo, jumlah_transaksi (angka),
  kategori, kota (teks), aktif (boolean).
- Terbukti reproducible (dibuat dua kali, hasil identik), tanpa nilai kosong.

## 4. Pengaturan Format (dikunci)
| Format | Pengaturan |
|---|---|
| CSV | pandas to_csv / read_csv, index=False |
| JSON | to_json orient="records" / read_json |
| Parquet | engine pyarrow, kompresi bawaan, index=False |

Verifikasi round-trip: ketiga format terbaca kembali identik dengan dataset asli.
Ukuran file: CSV 5,98 MB, JSON 16,26 MB, Parquet 2,81 MB.

## 5. Protokol Pengukuran
- Jam: time.perf_counter(), hasil dalam milidetik (ms).
- Warm-up: 3 putaran, tidak dicatat.
- Pengulangan: n = 30 per kondisi (satu nilai per operasi tiap putaran).
- gc.collect() dipanggil sebelum tiap pengukuran.
- Urutan operasi diacak tiap putaran dengan seed tetap 123.
- Dataset dan file yang sama dipakai di semua putaran (desain berpasangan).
- Jeda pendingin 3 detik antar putaran (tidak ikut diukur).
- Pengujian tulis memakai file khusus data/bench_tulis.*.

Perintah run final:
python benchmark.py --runs 30 --warmup 3 --cooldown 3 --output results/hasil_benchmark.csv

## 6. Kontrol Kondisi Uji (run final)
- Charger terpasang: ya
- OneDrive dan Google Drive: tidak sinkron
- Chrome dan VS Code: ditutup (menurut keterangan peneliti)
- Laptop tidak disentuh selama proses (menurut keterangan peneliti)
- Dijalankan dari Command Prompt
- Aplikasi latar belakang lain dan proses Windows tidak dikontrol sepenuhnya
- Power plan Balanced (tidak diubah)

## 7. Riwayat Run
| Run | Kondisi | Hasil |
|---|---|---|
| Uji coba | 5 putaran, warm-up 1, tanpa jeda; hanya untuk menguji skrip | Struktur file benar; tidak dianalisis |
| Run final | 30 putaran, warm-up 3, jeda 3 detik; kondisi pada bagian 6 | Struktur data valid; stabil (SD kecil); lihat bagian 8 untuk drift |

Run final ditetapkan sebagai data final sebelum hasilnya dilihat, apa pun angkanya,
agar tidak ada pemilihan data berdasarkan hasil perbandingan antar format.

Catatan praeksperimen: pada percobaan awal sebelum pengulangan ini, run tanpa jeda
antar putaran menunjukkan waktu yang cenderung naik (korelasi Spearman sekitar 0,69
sampai 0,77), sehingga jeda 3 detik dipilih. Data percobaan awal tidak disimpan
dan tidak dipakai dalam analisis.

## 8. Hasil Pemeriksaan Data Final
- Bentuk (30, 6); kolom sesuai template dosen; tanpa sel kosong; Run berurutan 1-30; semua nilai > 0.
- Rasio max/median semua kolom di bawah 2 (tertinggi Parquet Read 1,58;
  lonjakan tunggal 12,60 ms pada Run 30; hanya dilaporkan, tidak dihapus).
- Drift (korelasi Spearman dengan nomor Run; ambang sekitar +-0,36 untuk n = 30):
  CSV Read -0,28; Parquet Read 0,12; CSV Write -0,28; Parquet Write -0,11
  (tidak ada tren berarti); JSON Read -0,61 (tren turun kecil, sekitar 2,4%,
  dari 255,83 ke 249,81 ms antara kelompok Run 1-10 dan Run 21-30).

## 9. Keterbatasan (Threats to Validity)
- Cache sistem: file dibaca setelah ditulis, sehingga sebagian terbaca dari
  cache memori Windows (kondisi "cache hangat").
- Power plan Balanced; suhu dan frekuensi CPU tidak dikunci dan tidak dipantau.
- JSON Read menunjukkan tren turun kecil; penyebabnya belum dibuktikan.
- Lonjakan tunggal pada Parquet Read (Run 30).
- Pencatatan kondisi (aplikasi ditutup, laptop tidak disentuh) berdasarkan keterangan peneliti.
- Hanya satu run final, satu perangkat, dan satu ukuran dataset.
- Waktu tulis JSON tidak termasuk template dosen (data tambahan).

## 10. Luaran
- results/hasil_benchmark.csv : data utama final (30 baris, 5 kolom template dosen)
- results/hasil_benchmark_ekstra.csv : waktu tulis JSON (tambahan)
- results/spesifikasi_sistem.txt, results/ukuran_file.csv, requirements.txt
- Skrip: catat_spesifikasi.py, buat_dataset.py, simpan_format.py,
  benchmark.py, cek_data.py, cek_drift.py