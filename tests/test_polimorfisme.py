"""T03 - Polimorfisme, abstraksi, OCP & LSP pada hierarki Kegiatan."""
import unittest
from datetime import date

from anggota import Anggota
from divisi import Divisi
from kegiatan import EventHima, Kegiatan, RapatPleno
from sistem_hadir import SistemHadir


class WorkshopBaru(Kegiatan):
    """Jenis kegiatan baru, hanya ada di tes: bukti OCP (tanpa ubah kode lama)."""

    def lihat_detail(self) -> str:
        return f"[Workshop] {self._nama} | {self._tanggal:%d-%m-%Y} | Periode {self._periode}"


class TestPolimorfisme(unittest.TestCase):
    def setUp(self):
        self.event = EventHima("K01", "Seminar Nasional", date(2026, 5, 10), "2026", "Seminar")
        self.pleno = RapatPleno("K02", "Rapat Pleno 1", date(2026, 5, 20), "2026", 1)

    def test_kegiatan_abstrak_tidak_bisa_diinstansiasi(self):
        with self.assertRaises(TypeError):
            Kegiatan("K00", "X", date(2026, 1, 1), "2026")

    def test_turunan_adalah_kegiatan(self):
        self.assertIsInstance(self.event, Kegiatan)
        self.assertIsInstance(self.pleno, Kegiatan)

    def test_lihat_detail_berbeda_tiap_jenis(self):
        self.assertEqual(
            self.event.lihat_detail(),
            "[Event HIMA] Seminar Nasional | 10-05-2026 | Periode 2026 | Kategori: Seminar")
        self.assertEqual(
            self.pleno.lihat_detail(),
            "[Rapat Pleno] Rapat Pleno 1 | 20-05-2026 | Periode 2026 | Pleno ke-1")

    def test_satu_antarmuka_untuk_semua_jenis(self):
        daftar = [self.event, self.pleno]
        for kegiatan in daftar:  # dipanggil tanpa memeriksa jenis
            with self.subTest(jenis=type(kegiatan).__name__):
                self.assertIsInstance(kegiatan.lihat_detail(), str)

    def test_metode_khusus_turunan(self):
        self.assertIn("dikelola panitia", self.event.kelola_event())
        self.assertIn("Rekap Pleno ke-1", self.pleno.buat_rekap_pleno())

    def test_jenis_baru_bisa_ditambah_tanpa_ubah_kode_lama(self):
        workshop = WorkshopBaru("K03", "Workshop Python", date(2026, 6, 1), "2026")
        self.assertIsInstance(workshop, Kegiatan)
        self.assertEqual(
            workshop.lihat_detail(),
            "[Workshop] Workshop Python | 01-06-2026 | Periode 2026")
        # SistemHadir tetap berjalan memakai jenis baru (LSP)
        sistem = SistemHadir()
        divisi = Divisi("D01", "Divisi Humas")
        sistem.tambah_divisi(divisi)
        kesi = Anggota("A01", "Kesi", divisi)
        sistem.tambah_anggota(kesi)
        sistem.tambah_kegiatan(workshop)
        sistem.catat_absensi(workshop, kesi, "Hadir")
        self.assertEqual(sistem.rekap_absensi(workshop)["daftar"], [("Kesi", "Hadir")])


if __name__ == "__main__":
    unittest.main()