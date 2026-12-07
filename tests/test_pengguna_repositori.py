import os
import importlib
import sqlite3
import tempfile
import unittest

from pengguna import Admin, Pengurus
from repositori_memori import RepositoriMemori
from repositori_sqlite import RepositoriSQLite
from sistem_hadir import SistemHadir

try:
    keamanan = importlib.import_module("werkzeug.security")
    check_password_hash = keamanan.check_password_hash
    generate_password_hash = keamanan.generate_password_hash
except ImportError:
    check_password_hash = None
    generate_password_hash = None


class UjiPenggunaKontrak:
    """Skenario pengguna yang sama dijalankan ke semua jenis repositori."""

    def buat_repo(self):
        raise NotImplementedError

    def setUp(self):
        self.sistem = SistemHadir(self.buat_repo())

    def test_koleksi_pengguna_tersedia_dan_kosong(self):
        self.assertEqual(self.sistem.daftar_pengguna, [])

    def test_tambah_dan_cari_admin_dan_pengurus(self):
        admin = self.sistem.tambah_pengguna(Admin(None, "Admin", "admin", "hash-a"))
        pengurus = self.sistem.tambah_pengguna(Pengurus(None, "Sari", "sari", "hash-s"))
        self.assertIsInstance(admin, Admin)
        self.assertIsInstance(pengurus, Pengurus)
        self.assertEqual((admin.id_pengguna, pengurus.id_pengguna), (1, 2))
        self.assertIs(self.sistem.cari_pengguna_username("admin"), admin)
        self.assertEqual(self.sistem.cari_pengguna_username("sari").peran, "pengurus")
        self.assertEqual(self.sistem.cari_pengguna_username("sari").password_hash, "hash-s")

    def test_cari_tidak_membedakan_huruf_besar_kecil_dan_spasi(self):
        admin = self.sistem.tambah_pengguna(Admin(None, "Admin", "admin", "hash-a"))
        self.assertIs(self.sistem.cari_pengguna_username("  ADMIN "), admin)

    def test_cari_username_tidak_ada_mengembalikan_none(self):
        self.assertIsNone(self.sistem.cari_pengguna_username("tidak-ada"))
        self.assertIsNone(self.sistem.cari_pengguna_username("   "))

    def test_cari_username_bukan_teks_ditolak(self):
        with self.assertRaises(TypeError):
            self.sistem.cari_pengguna_username(None)

    def test_username_kembar_ditolak_dan_data_tidak_berubah(self):
        self.sistem.tambah_pengguna(Admin(None, "Admin", "admin", "hash-a"))
        with self.assertRaises(ValueError):
            self.sistem.tambah_pengguna(Pengurus(None, "Palsu", "ADMIN", "hash-lain"))
        self.assertEqual(len(self.sistem.daftar_pengguna), 1)
        self.assertEqual(self.sistem.cari_pengguna_username("admin").password_hash, "hash-a")

    def test_id_eksplisit_kembar_ditolak(self):
        self.sistem.tambah_pengguna(Admin(5, "Admin", "admin", "hash-a"))
        with self.assertRaises(ValueError):
            self.sistem.tambah_pengguna(Pengurus(5, "Sari", "sari", "hash-s"))
        baru = self.sistem.tambah_pengguna(Pengurus(None, "Sari", "sari", "hash-s"))
        self.assertEqual(baru.id_pengguna, 6)

    def test_pengguna_tidak_valid_ditolak(self):
        with self.assertRaises(ValueError):
            self.sistem.tambah_pengguna(None)
        with self.assertRaises(TypeError):
            self.sistem.tambah_pengguna("admin")

    def test_daftar_pengguna_mengembalikan_salinan(self):
        self.sistem.tambah_pengguna(Admin(None, "Admin", "admin", "hash-a"))
        self.sistem.daftar_pengguna.clear()
        self.assertEqual(len(self.sistem.daftar_pengguna), 1)


class UjiPenggunaMemori(UjiPenggunaKontrak, unittest.TestCase):
    def buat_repo(self):
        return RepositoriMemori()


class UjiPenggunaSQLite(UjiPenggunaKontrak, unittest.TestCase):
    def folder(self):
        pembuat = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(pembuat.cleanup)
        return pembuat.name

    def buka(self, path=":memory:"):
        repo = RepositoriSQLite(path)
        self.addCleanup(repo.tutup)
        return repo

    def buat_repo(self):
        return self.buka()

    def test_repositori_menolak_username_kembar_tanpa_menghapus_data_lama(self):
        repo = self.buka()
        repo.tambah("pengguna", Admin(1, "Admin", "admin", "hash-a"))
        with self.assertRaises(ValueError):
            repo.tambah("pengguna", Pengurus(2, "Palsu", "Admin", "hash-lain"))
        semua = repo.semua("pengguna")
        self.assertEqual([p.username for p in semua], ["admin"])

    def test_repositori_menolak_id_belum_ditetapkan(self):
        repo = self.buka()
        with self.assertRaises(ValueError):
            repo.tambah("pengguna", Admin(None, "Admin", "admin", "hash-a"))
        self.assertEqual(repo.semua("pengguna"), [])

    def test_pengguna_bertahan_setelah_ditutup(self):
        path = os.path.join(self.folder(), "hadir.db")
        s1 = SistemHadir(self.buka(path))
        s1.tambah_pengguna(Admin(None, "Admin", "admin", "hash-a"))
        s1.tambah_pengguna(Pengurus(None, "Sari", "sari", "hash-s"))
        s1._repo.tutup()

        s2 = SistemHadir(self.buka(path))
        admin = s2.cari_pengguna_username("admin")
        self.assertIsInstance(admin, Admin)
        self.assertEqual(admin.id_pengguna, 1)
        self.assertIsInstance(s2.cari_pengguna_username("sari"), Pengurus)
        self.assertIs(type(s2.daftar_pengguna[0]), Admin)
        baru = s2.tambah_pengguna(Pengurus(None, "Budi", "budi", "hash-b"))
        self.assertEqual(baru.id_pengguna, 3)
        with self.assertRaises(ValueError):
            s2.tambah_pengguna(Pengurus(None, "Kembar", "SARI", "hash-x"))

    def test_database_lama_tanpa_tabel_pengguna_tetap_bisa_dibuka(self):
        path = os.path.join(self.folder(), "lama.db")
        koneksi = sqlite3.connect(path)
        koneksi.executescript(
            "CREATE TABLE divisi (id TEXT PRIMARY KEY, nama TEXT NOT NULL);"
            "INSERT INTO divisi VALUES ('D01', 'Divisi Humas');"
        )
        koneksi.commit()
        koneksi.close()

        sistem = SistemHadir(self.buka(path))
        self.assertEqual(len(sistem.daftar_divisi), 1)
        sistem.tambah_pengguna(Admin(None, "Admin", "admin", "hash-a"))
        self.assertEqual(len(sistem.daftar_pengguna), 1)

    def test_peran_tidak_dikenal_di_database_ditolak(self):
        path = os.path.join(self.folder(), "rusak.db")
        self.buka(path).tutup()
        koneksi = sqlite3.connect(path)
        koneksi.execute("INSERT INTO pengguna VALUES (1, 'X', 'x', 'hash', 'superadmin')")
        koneksi.commit()
        koneksi.close()
        with self.assertRaises(ValueError):
            RepositoriSQLite(path)

    @unittest.skipIf(generate_password_hash is None, "werkzeug tidak terpasang")
    def test_password_tersimpan_sebagai_hash_bukan_teks_asli(self):
        path = os.path.join(self.folder(), "hadir.db")
        hash_admin = generate_password_hash("rahasia123")
        s1 = SistemHadir(self.buka(path))
        s1.tambah_pengguna(Admin(None, "Admin", "admin", hash_admin))
        s1._repo.tutup()

        koneksi = sqlite3.connect(path)
        (tersimpan,) = koneksi.execute("SELECT password_hash FROM pengguna").fetchone()
        koneksi.close()
        self.assertEqual(tersimpan, hash_admin)
        self.assertNotIn("rahasia123", tersimpan)

        s2 = SistemHadir(self.buka(path))
        admin = s2.cari_pengguna_username("admin")
        self.assertTrue(check_password_hash(admin.password_hash, "rahasia123"))
        self.assertFalse(check_password_hash(admin.password_hash, "salah"))


if __name__ == "__main__":
    unittest.main()
