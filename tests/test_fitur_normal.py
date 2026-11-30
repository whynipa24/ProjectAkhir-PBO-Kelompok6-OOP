"""T01 - Fitur normal: data valid -> absensi tercatat & rekap benar (F01-F04, F09, F10).

Datanya sama dengan skenario yang dijalankan lewat main.py pada Gambar 3.
"""
import unittest
from datetime import date

from anggota import Anggota
from divisi import Divisi
from kegiatan import EventHima, RapatPleno
from sistem_hadir import SistemHadir


class TestFiturNormal(unittest.TestCase):
    def setUp(self):
        self.sistem = SistemHadir()
        self.kominfo = Divisi("D01", "Kominfo")
        self.humas = Divisi("D02", "Humas")
        self.sistem.tambah_divisi(self.kominfo)
        self.sistem.tambah_divisi(self.humas)
        self.kesi = Anggota("A01", "Kesi", self.kominfo)
        self.yuni = Anggota("A02", "Yuni", self.kominfo)
        self.wishes = Anggota("A03", "Wishes", self.humas)
        self.ariq = Anggota("A04", "Ariq", self.humas)
        for anggota in (self.kesi, self.yuni, self.wishes, self.ariq):
            self.sistem.tambah_anggota(anggota)
        self.seminar = EventHima("K01", "Seminar Nasional Sains Teknologi",
                                 date(2026, 11, 29), "2025/2026", "Seminar")
        self.pleno = RapatPleno("K02", "Rapat Pleno 1", date(2026, 12, 6), "2025/2026", 1)
        self.sistem.tambah_kegiatan(self.seminar)
        self.sistem.tambah_kegiatan(self.pleno)

    def _catat_skenario_gambar_3(self):
        self.sistem.catat_absensi(self.seminar, self.kesi, "Hadir")
        self.sistem.catat_absensi(self.seminar, self.yuni, "Izin")
        self.sistem.catat_absensi(self.seminar, self.wishes, "Hadir")
        self.sistem.catat_absensi(self.seminar, self.ariq, "Sakit")

    def test_anggota_masuk_ke_divisinya(self):
        self.assertEqual(self.kominfo.jumlah_anggota(), 2)
        self.assertEqual(self.humas.jumlah_anggota(), 2)
        self.assertEqual(len(self.sistem.daftar_anggota), 4)

    def test_catat_absensi_baru(self):
        absensi = self.sistem.catat_absensi(self.seminar, self.kesi, "Hadir")
        self.assertEqual(absensi.status, "Hadir")
        self.assertEqual(len(self.sistem.daftar_absensi), 1)

    def test_rekap_per_kegiatan(self):
        self._catat_skenario_gambar_3()
        rekap = self.sistem.rekap_absensi(self.seminar)
        self.assertEqual(rekap["daftar"], [("Kesi", "Hadir"), ("Yuni", "Izin"),
                                           ("Wishes", "Hadir"), ("Ariq", "Sakit")])
        self.assertEqual(rekap["jumlah"], {"Hadir": 2, "Izin": 1, "Sakit": 1, "Alpa": 0})
        self.assertEqual(sum(rekap["jumlah"].values()), len(rekap["daftar"]))

    def test_rekap_per_divisi_semua_kegiatan(self):
        self._catat_skenario_gambar_3()
        hasil = self.sistem.rekap_per_divisi()
        self.assertEqual(hasil["Kominfo"], {"Hadir": 1, "Izin": 1, "Sakit": 0, "Alpa": 0})
        self.assertEqual(hasil["Humas"], {"Hadir": 1, "Izin": 0, "Sakit": 1, "Alpa": 0})

    def test_rekap_per_divisi_satu_kegiatan(self):
        self._catat_skenario_gambar_3()
        self.sistem.catat_absensi(self.pleno, self.ariq, "Hadir")
        hasil = self.sistem.rekap_per_divisi(self.pleno)
        self.assertEqual(hasil, {"Humas": {"Hadir": 1, "Izin": 0, "Sakit": 0, "Alpa": 0}})

    def test_rekap_kosong_sebelum_ada_absensi(self):
        self.assertEqual(self.sistem.rekap_per_divisi(), {})
        self.assertEqual(self.sistem.rekap_absensi(self.seminar)["daftar"], [])


if __name__ == "__main__":
    unittest.main()