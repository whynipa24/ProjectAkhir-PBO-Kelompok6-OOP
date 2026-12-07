import os
import tempfile
import unittest
from datetime import date

from anggota import Anggota
from divisi import Divisi
from kegiatan import EventHima, RapatPleno
from repositori_memori import RepositoriMemori
from repositori_sqlite import RepositoriSQLite
from sistem_hadir import SistemHadir


class UjiKontrakRepositori:
    """Uji yang sama dijalankan ke semua jenis repositori (bukti LSP/OCP)."""

    def buat_repo(self):
        raise NotImplementedError

    def setUp(self):
        self.sistem = SistemHadir(self.buat_repo())
        self.humas = Divisi("D01", "Divisi Humas")
        self.sistem.tambah_divisi(self.humas)
        self.budi = Anggota("A01", "Budi", self.humas)
        self.sistem.tambah_anggota(self.budi)
        self.seminar = EventHima("K01", "Seminar", date(2026, 5, 10), "2026", "Seminar")
        self.sistem.tambah_kegiatan(self.seminar)

    def test_catat_ubah_hapus_absensi(self):
        self.sistem.catat_absensi(self.seminar, self.budi, "Hadir")
        self.sistem.ubah_absensi(self.seminar, self.budi, "Sakit")
        self.assertEqual(self.sistem.rekap_absensi(self.seminar)["jumlah"]["Sakit"], 1)
        self.sistem.hapus_absensi(self.seminar, self.budi)
        self.assertEqual(self.sistem.daftar_absensi, [])

    def test_koleksi_tidak_dikenal(self):
        with self.assertRaises(ValueError):
            self.sistem._repo.semua("lain")

    def test_semua_mengembalikan_salinan(self):
        self.sistem.daftar_anggota.clear()
        self.assertEqual(len(self.sistem.daftar_anggota), 1)


class UjiMemori(UjiKontrakRepositori, unittest.TestCase):
    def buat_repo(self):
        return RepositoriMemori()


class UjiSQLite(UjiKontrakRepositori, unittest.TestCase):
    def buat_repo(self):
        repo = RepositoriSQLite(":memory:")
        self.addCleanup(repo.tutup)
        return repo

    def test_data_bertahan_setelah_ditutup(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "hadir.db")
            s1 = SistemHadir(RepositoriSQLite(path))
            d = Divisi("D01", "Divisi Humas")
            s1.tambah_divisi(d)
            a = Anggota("A01", "Budi", d)
            s1.tambah_anggota(a)
            k = RapatPleno("K02", "Pleno 1", date(2026, 5, 20), "2026", 1)
            s1.tambah_kegiatan(k)
            s1.catat_absensi(k, a, "Alpa")
            s1.ubah_absensi(k, a, "Izin")
            s1._repo.tutup()

            s2 = SistemHadir(RepositoriSQLite(path))
            k2 = s2.daftar_kegiatan[0]
            self.assertIsInstance(k2, RapatPleno)
            self.assertEqual(s2.rekap_absensi(k2)["daftar"], [("Budi", "Izin")])
            self.assertEqual(s2.daftar_divisi[0].jumlah_anggota(), 1)
            s2._repo.tutup()


if __name__ == "__main__":
    unittest.main()
