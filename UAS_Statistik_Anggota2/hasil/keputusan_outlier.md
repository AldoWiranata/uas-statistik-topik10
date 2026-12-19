\# Keputusan Outlier - Topik 10 (JSON vs CSV vs Parquet)

Peran: Anggota 2 (Data Management dan Descriptive Analyst)



\## Aturan deteksi

Tukey IQR: outlier jika nilai < Q1 - 1,5 x IQR atau > Q3 + 1,5 x IQR.

Hasil: 10 dari 180 data (5,6%) tertandai. Rinciannya ada di hasil/outlier\_log.csv.



\## Keputusan

Semua 10 titik DIPERTAHANKAN pada dataset analisis. Tidak ada data yang dihapus

atau diubah. Titik-titik ini ditandai pada boxplot dan dilaporkan sebagai keterbatasan.



\## Alasan

1\. Semua nilai positif dan bersatuan sama; tidak ada catatan kesalahan pengukuran

&#x20;  atau pencatatan dari Anggota 1.

2\. Sembilan dari sepuluh titik berada di sisi atas (lebih lambat), pola ekor kanan

&#x20;  yang lazim pada waktu eksekusi.

3\. Menghapus satu titik memutus pasangan Run (desain berpasangan) dan berarti

&#x20;  memilih data berdasarkan hasil.

4\. Dampak pada pusat data kecil: mean berubah paling besar 1,9% (Parquet Read

&#x20;  8,17 -> 8,02 ms) dan median nyaris tidak berubah. Yang berubah terutama SD

&#x20;  (turun 20% sampai 49% bila outlier dikeluarkan). Lihat hasil/sensitivitas\_outlier.csv.



\## Tindak lanjut

\- Konfirmasi ke Anggota 1: adakah kejadian khusus saat Run 30 (Parquet Read) dan

&#x20; Run 9-11 (CSV Write, tiga outlier berurutan)?

\- Serahkan outlier\_log.csv dan sensitivitas\_outlier.csv ke Anggota 3 sebagai informasi

&#x20; untuk memilih uji dan analisis sensitivitas.

\- Keputusan ditinjau kembali jika Anggota 1 melaporkan kesalahan teknis pada Run tertentu.

