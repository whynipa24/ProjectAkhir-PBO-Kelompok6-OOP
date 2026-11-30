# SI-HADIR
### Sistem Informasi Kehadiran HIMA Sistem Informasi

## Deskripsi Proyek

SI-HADIR merupakan aplikasi berbasis Python yang dikembangkan untuk membantu pengelolaan administrasi kehadiran anggota Himpunan Mahasiswa Program Studi Sistem Informasi (HIMA).

Sistem ini dirancang untuk mempermudah pencatatan kehadiran anggota dalam berbagai kegiatan organisasi, seperti event HIMA dan rapat pleno. Pengelolaan data dilakukan berdasarkan anggota dan divisi sehingga informasi kehadiran dapat tersusun lebih terstruktur.

## Tujuan

1. Mempermudah proses pencatatan kehadiran anggota HIMA.
2. Mengelola data anggota berdasarkan divisi.
3. Mengelola informasi kegiatan organisasi.
4. Menyediakan rekapitulasi kehadiran berdasarkan kegiatan dan divisi.
5. Mengurangi ketergantungan pada pencatatan absensi secara manual.

## Fitur Sistem

- Pengelolaan data anggota.
- Pengelolaan data divisi.
- Pengelolaan kegiatan HIMA dan rapat pleno.
- Pencatatan dan perubahan status kehadiran anggota (Hadir, Izin, Sakit, Alpa).
- Rekapitulasi absensi berdasarkan kegiatan.
- Rekapitulasi absensi berdasarkan divisi.
- Validasi data: masukan yang tidak valid ditolak dengan pesan kesalahan tanpa menghentikan program.

## Menu Program

| Menu | Fungsi |
|---|---|
| 1 | Tambah divisi |
| 2 | Tambah anggota |
| 3 | Tambah kegiatan (Event HIMA atau Rapat Pleno) |
| 4 | Catat absensi |
| 5 | Lihat daftar (divisi, anggota, atau kegiatan) |
| 6 | Detail kegiatan |
| 7 | Rekap absensi per kegiatan |
| 8 | Rekap per divisi |
| 0 | Keluar |

## Teknologi yang Digunakan

- Bahasa Pemrograman: Python 3 (diuji pada versi 3.14.4)
- Konsep Pemrograman: Object-Oriented Programming (OOP)
- Pengujian: unittest (bawaan Python)
- Platform Pengembangan: Visual Studio Code
- Version Control: Git dan GitHub

## Struktur Repository

```text
ProjectAkhir-PBO-Kelompok6-OOP/
│
├── absensi.py
├── anggota.py
├── divisi.py
├── kegiatan.py
├── main.py
├── sistem_hadir.py
├── .gitignore
├── README.md
└── tests/
    ├── __init__.py
    ├── test_absensi_ganda.py
    ├── test_fitur_normal.py
    ├── test_polimorfisme.py
    └── test_validasi.py
```

## Cara Menjalankan Program

1. Pastikan Python sudah terpasang pada komputer (periksa dengan `python --version`).
2. Clone repository SI-HADIR.
3. Buka folder proyek melalui Visual Studio Code atau terminal.
4. Jalankan program melalui perintah:

```bash
python main.py
```

Program hanya memakai library standar Python, jadi tidak ada yang perlu dipasang.
Data disimpan di memori, jadi hilang saat program ditutup.

## Cara Menjalankan Pengujian

Dari folder utama proyek, jalankan:

```bash
python -m unittest discover -v
```

Pengujian terdiri dari 26 uji dalam empat berkas: fitur normal, validasi, polimorfisme, dan absensi ganda.

## Anggota Kelompok 6

| Nama | NIM |
|---|---|
| Wishes Kristina Daeli | F1E125013 |
| Kesi Suci Anggraini | F1E125017 |
| Ariq Furqon Mu'ammar | F1E125023 |
| Wahyuni | F1E125036 |

## Status Pengembangan

Proyek ini dikembangkan sebagai tugas akhir mata kuliah Pemrograman Berorientasi Objek (PBO) oleh Kelompok 6. Versi ini merupakan hasil Milestone 2. Penyimpanan data ke berkas atau database serta fitur login belum tersedia dan direncanakan pada pengembangan lanjutan.