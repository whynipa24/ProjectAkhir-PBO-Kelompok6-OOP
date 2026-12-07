# SI-HADIR
### Sistem Informasi Kehadiran HIMA Sistem Informasi

## Deskripsi Proyek

SI-HADIR merupakan aplikasi berbasis web yang dikembangkan menggunakan Python dan Flask untuk membantu pengelolaan administrasi kehadiran anggota Himpunan Mahasiswa Program Studi Sistem Informasi (HIMA).

Aplikasi ini dirancang untuk mempermudah pengelolaan data anggota, divisi, kegiatan organisasi, pencatatan absensi, serta rekapitulasi kehadiran. Data disimpan menggunakan database SQLite agar pengelolaan informasi lebih terstruktur dan berkelanjutan.

## Tujuan

1. Mempermudah proses pencatatan kehadiran anggota HIMA.
2. Mengelola data anggota berdasarkan divisi.
3. Mengelola informasi kegiatan organisasi.
4. Menyediakan rekapitulasi kehadiran berdasarkan kegiatan dan divisi.
5. Mengurangi ketergantungan pada pencatatan absensi secara manual.

## Fitur Sistem

- **Login dan Logout:** Mengatur akses pengguna ke dalam aplikasi.
- **Pengelolaan Divisi:** Menambah, melihat, mengubah, dan menghapus data divisi.
- **Pengelolaan Anggota:** Menambah, melihat, mengubah, dan menghapus data anggota.
- **Pengelolaan Kegiatan:** Mengelola kegiatan HIMA dan rapat pleno.
- **Pencatatan Absensi:** Mencatat status kehadiran anggota, yaitu Hadir, Izin, Sakit, dan Alpa.
- **Rekapitulasi Absensi:** Menampilkan rekapitulasi kehadiran berdasarkan kegiatan dan divisi.
- **Validasi Data:** Memeriksa masukan pengguna dan menampilkan pesan kesalahan apabila data tidak valid.
- **Pembatasan Hak Akses:** Membedakan akses pengguna berdasarkan peran.

## Teknologi yang Digunakan

- Bahasa Pemrograman: Python
- Framework Web: Flask
- Database: SQLite
- Konsep Pemrograman: Object-Oriented Programming (OOP)
- Pengujian: Pytest
- Platform Pengembangan: Visual Studio Code
- Version Control: Git dan GitHub

## Struktur Repository

```text
ProjectAkhir-PBO-Kelompok6-OOP/
│
├── .github/
│   └── workflows/
│
├── docs/
│   └── screenshot/
│
├── tests/
│   ├── test_absensi_ganda.py
│   ├── test_fitur_normal.py
│   ├── test_kegiatan_m3.py
│   ├── test_pengguna_repositori.py
│   ├── test_polimorfisme.py
│   ├── test_repositori.py
│   └── test_validasi.py
│
├── web/
│   ├── routes/
│   │   ├── absensi_rekap.py
│   │   ├── auth.py
│   │   ├── divisi_anggota.py
│   │   └── kegiatan.py
│   │
│   ├── static/
│   │   └── css/
│   │       └── style.css
│   │
│   ├── templates/
│   └── app.py
│
├── absensi.py
├── anggota.py
├── auth.py
├── divisi.py
├── kegiatan.py
├── pengguna.py
├── repositori.py
├── repositori_memori.py
├── repositori_sqlite.py
├── sistem_hadir.py
├── seed.py
├── main.py
├── requirements.txt
├── README.md
└── si_hadir.db
```

## Cara Menjalankan Aplikasi

1. Pastikan Python sudah terpasang pada komputer.
2. Clone repository SI-HADIR.
3. Buka folder proyek melalui Visual Studio Code atau terminal.
4. Instal dependensi dengan perintah:

```bash
pip install -r requirements.txt
```

5. Jalankan aplikasi menggunakan perintah:

```bash
python -m web.app
```

6. Buka browser dan akses alamat:

```text
http://127.0.0.1:5000
```

## Cara Menjalankan Pengujian

Pengujian dilakukan menggunakan Pytest.

Dari folder utama proyek, jalankan perintah:

```bash
python -m pytest
```

Untuk menampilkan hasil pengujian secara lebih terperinci, gunakan:

```bash
python -m pytest -v
```

## Anggota Kelompok 6

| Nama | NIM |
|---|---|
| Wishes Kristina Daeli | F1E125013 |
| Kesi Suci Anggraini | F1E125017 |
| Ariq Furqon Mu'ammar | F1E125023 |
| Wahyuni | F1E125036 |

## Status Pengembangan

Proyek ini dikembangkan sebagai tugas akhir mata kuliah Pemrograman Berorientasi Objek (PBO) oleh Kelompok 6.

Pada pengembangan Milestone 3, SI-HADIR dikembangkan menjadi aplikasi berbasis web menggunakan Flask dengan penyimpanan data SQLite, sistem autentikasi pengguna, serta pengelolaan data organisasi dan kehadiran anggota.