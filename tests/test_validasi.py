"""T02 - Validasi: data tidak valid ditolak dengan ValueError (F06, NF03)."""
import unittest
from datetime import date

from absensi import Absensi
from anggota import Anggota
from divisi import Divisi
from kegiatan import EventHima, RapatPleno
from sistem_hadir import SistemHadir


class TestValidasiAbsensi(unittest.TestCase):
    def setUp(self):
        self.divisi = Divisi("D01", "Divisi Humas")
        self.kesi = Anggota("A01", "Kesi", self.divisi)
        self.seminar = EventHima("K01", "Seminar Nasional", date(2026, 5, 10), "2026", "Seminar")

    def test_status_tidak_valid_ditolak_di_constructor(self):
        for salah in ("Telat", "Alfa", "hadir", "", None):
            with self.subTest(status=salah):
                with self.assertRaises(ValueError):
                    Absensi(self.seminar, self.kesi, salah)

    def test_pesan_error_menyebut_status_yang_diizinkan(self):
        with self.assertRaises(ValueError) as ctx:
            Absensi(self.seminar, self.kesi, "Telat")
        self.assertIn("Telat", str(ctx.exception))
        self.assertIn("Hadir, Izin, Sakit, Alpa", str(ctx.exception))

    def test_ubah_status_tidak_valid_tidak_mengubah_data(self):
        absensi = Absensi(self.seminar, self.kesi, "Izin")
        with self.assertRaises(ValueError):
            absensi.ubah_status("Telat")
        self.assertEqual(absensi.status, "Izin")

    def test_kegiatan_atau_anggota_none_ditolak(self):
        with self.assertRaises(ValueError):
            Absensi(None, self.kesi, "Hadir")
        with self.assertRaises(ValueError):
            Absensi(self.seminar, None, "Hadir")

    def test_property_status_read_only(self):
        absensi = Absensi(self.seminar, self.kesi, "Hadir")
        with self.assertRaises(AttributeError):
            absensi.status = "Izin"


class TestValidasiClassLain(unittest.TestCase):
    def setUp(self):
        self.divisi = Divisi("D01", "Divisi Humas")

    def test_anggota_tidak_valid(self):
        kasus = [("ID kosong", ("", "Kesi", self.divisi)),
                 ("Nama kosong", ("A01", "   ", self.divisi)),
                 ("Divisi None", ("A01", "Kesi", None))]
        for label, args in kasus:
            with self.subTest(kasus=label):
                with self.assertRaises(ValueError):
                    Anggota(*args)

    def test_divisi_kosong_ditolak(self):
        with self.assertRaises(ValueError):
            Divisi("", "Humas")
        with self.assertRaises(ValueError):
            Divisi("D01", "")

    def test_kegiatan_tidak_valid(self):
        with self.assertRaises(ValueError):
            EventHima("", "Seminar", date(2026, 5, 10), "2026", "Seminar")
        with self.assertRaises(ValueError):
            EventHima("K01", "Seminar", "10-05-2026", "2026", "Seminar")
        with self.assertRaises(ValueError):
            EventHima("K01", "Seminar", date(2026, 5, 10), "2026", "")
        with self.assertRaises(ValueError):
            RapatPleno("K02", "Pleno", date(2026, 5, 20), "2026", 0)

    def test_sistem_menolak_id_kembar_dan_data_belum_terdaftar(self):
        sistem = SistemHadir()
        sistem.tambah_divisi(self.divisi)
        kesi = Anggota("A01", "Kesi", self.divisi)
        sistem.tambah_anggota(kesi)
        seminar = EventHima("K01", "Seminar", date(2026, 5, 10), "2026", "Seminar")
        sistem.tambah_kegiatan(seminar)
        kasus = [
            ("ID divisi kembar", lambda: sistem.tambah_divisi(Divisi("D01", "Lain"))),
            ("ID anggota kembar", lambda: sistem.tambah_anggota(Anggota("A01", "Lain", self.divisi))),
            ("ID kegiatan kembar", lambda: sistem.tambah_kegiatan(
                EventHima("K01", "Lain", date(2026, 1, 1), "2026", "Seminar"))),
            ("Divisi belum terdaftar", lambda: sistem.tambah_anggota(
                Anggota("A09", "Tono", Divisi("D09", "Baru")))),
            ("Kegiatan belum terdaftar", lambda: sistem.catat_absensi(
                EventHima("K99", "X", date(2026, 1, 1), "2026", "Seminar"), kesi, "Hadir")),
            ("Anggota belum terdaftar", lambda: sistem.catat_absensi(
                seminar, Anggota("A99", "X", self.divisi), "Hadir")),
        ]
        for label, aksi in kasus:
            with self.subTest(kasus=label):
                with self.assertRaises(ValueError):
                    aksi()


if __name__ == "__main__":
    unittest.main()