"""T04 - Absensi ganda: satu pasangan (kegiatan, anggota) hanya punya satu catatan (F05, NF06)."""
import unittest
from datetime import date

from anggota import Anggota
from divisi import Divisi
from kegiatan import EventHima
from sistem_hadir import SistemHadir


class TestAbsensiGanda(unittest.TestCase):
    def setUp(self):
        self.sistem = SistemHadir()
        divisi = Divisi("D01", "Divisi Humas")
        self.sistem.tambah_divisi(divisi)
        self.kesi = Anggota("A01", "Kesi", divisi)
        self.yuni = Anggota("A02", "Yuni", divisi)
        self.sistem.tambah_anggota(self.kesi)
        self.sistem.tambah_anggota(self.yuni)
        self.seminar = EventHima("K01", "Seminar Nasional", date(2026, 5, 10), "2026", "Seminar")
        self.sistem.tambah_kegiatan(self.seminar)

    def test_catat_dua_kali_tidak_membuat_catatan_ganda(self):
        pertama = self.sistem.catat_absensi(self.seminar, self.kesi, "Alpa")
        kedua = self.sistem.catat_absensi(self.seminar, self.kesi, "Izin")
        self.assertEqual(len(self.sistem.daftar_absensi), 1)
        self.assertIs(pertama, kedua)
        self.assertEqual(kedua.status, "Izin")

    def test_pasangan_berbeda_tercatat_terpisah(self):
        self.sistem.catat_absensi(self.seminar, self.kesi, "Hadir")
        self.sistem.catat_absensi(self.seminar, self.yuni, "Hadir")
        self.assertEqual(len(self.sistem.daftar_absensi), 2)

    def test_rekap_tetap_akurat_setelah_ubah_status(self):
        self.sistem.catat_absensi(self.seminar, self.kesi, "Alpa")
        self.sistem.catat_absensi(self.seminar, self.kesi, "Izin")
        self.sistem.catat_absensi(self.seminar, self.yuni, "Hadir")
        rekap = self.sistem.rekap_absensi(self.seminar)
        self.assertEqual(rekap["jumlah"], {"Hadir": 1, "Izin": 1, "Sakit": 0, "Alpa": 0})
        self.assertEqual(sum(rekap["jumlah"].values()), len(rekap["daftar"]))

    def test_status_salah_pada_catatan_lama_tidak_merusak_data(self):
        self.sistem.catat_absensi(self.seminar, self.kesi, "Hadir")
        with self.assertRaises(ValueError):
            self.sistem.catat_absensi(self.seminar, self.kesi, "Telat")
        self.assertEqual(self.sistem.rekap_absensi(self.seminar)["jumlah"]["Hadir"], 1)
        self.assertEqual(len(self.sistem.daftar_absensi), 1)

    def test_salinan_daftar_tidak_mengubah_data_asli(self):
        salinan = self.sistem.daftar_anggota
        salinan.clear()
        self.assertEqual(len(self.sistem.daftar_anggota), 2)


if __name__ == "__main__":
    unittest.main()