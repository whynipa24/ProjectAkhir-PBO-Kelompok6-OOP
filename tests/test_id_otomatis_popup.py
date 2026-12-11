"""Tes ID otomatis (D01, A01, K01, ...) dan popup notifikasi di web."""
import unittest
from datetime import date

from anggota import Anggota
from divisi import Divisi
from kegiatan import EventHima
from repositori_memori import RepositoriMemori
from sistem_hadir import SistemHadir


class TesIdOtomatis(unittest.TestCase):
    def setUp(self):
        self.sistem = SistemHadir(RepositoriMemori())

    def test_id_pertama_dimulai_dari_01(self):
        self.assertEqual(self.sistem.buat_id_divisi(), "D01")
        self.assertEqual(self.sistem.buat_id_anggota(), "A01")
        self.assertEqual(self.sistem.buat_id_kegiatan(), "K01")

    def test_id_naik_setelah_dipakai(self):
        humas = Divisi(self.sistem.buat_id_divisi(), "Humas")
        self.sistem.tambah_divisi(humas)
        self.assertEqual(self.sistem.buat_id_divisi(), "D02")
        self.sistem.tambah_anggota(Anggota(self.sistem.buat_id_anggota(), "Budi", humas))
        self.assertEqual(self.sistem.buat_id_anggota(), "A02")
        self.sistem.tambah_kegiatan(
            EventHima(self.sistem.buat_id_kegiatan(), "Seminar", date(2026, 5, 1), "2026", "Seminar"))
        self.assertEqual(self.sistem.buat_id_kegiatan(), "K02")

    def test_id_melanjutkan_nomor_terbesar_dan_abaikan_format_lain(self):
        self.sistem.tambah_divisi(Divisi("D09", "A"))
        self.sistem.tambah_divisi(Divisi("XYZ", "B"))
        self.assertEqual(self.sistem.buat_id_divisi(), "D10")

    def test_id_lebih_dari_dua_digit(self):
        self.sistem.tambah_divisi(Divisi("D99", "A"))
        self.assertEqual(self.sistem.buat_id_divisi(), "D100")


class TesSQLiteLintasThread(unittest.TestCase):
    def test_simpan_dari_thread_lain_tidak_error(self):
        import threading

        from repositori_sqlite import RepositoriSQLite

        sistem = SistemHadir(RepositoriSQLite(":memory:"))
        galat = []

        def kerja():
            try:
                sistem.tambah_divisi(Divisi(sistem.buat_id_divisi(), "Humas"))
            except Exception as e:  # noqa: BLE001
                galat.append(e)

        t = threading.Thread(target=kerja)
        t.start()
        t.join()
        self.assertEqual(galat, [])
        self.assertEqual([d.id_divisi for d in sistem.daftar_divisi], ["D01"])


class TesWebIdDanPopup(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            import flask  # noqa: F401
        except ImportError:
            raise unittest.SkipTest("Flask belum terpasang") from None

    def setUp(self):
        from auth import hash_password
        from pengguna import Admin
        from web.app import create_app

        self.sistem = SistemHadir(RepositoriMemori())
        self.sistem.tambah_pengguna(Admin(None, "Admin", "admin", hash_password("rahasia")))
        self.app = create_app(self.sistem)
        self.app.config["TESTING"] = True
        self.klien = self.app.test_client()

    def _login(self):
        return self.klien.post("/login", data={"username": "admin", "password": "rahasia"},
                               follow_redirects=True)

    def test_login_berhasil_tanpa_popup(self):
        html = self._login().get_data(as_text=True)
        self.assertNotIn('id="popup"', html)
        self.assertNotIn("Selamat datang,", html)

    def test_login_gagal_popup_merah(self):
        r = self.klien.post("/login", data={"username": "admin", "password": "salah"})
        html = r.get_data(as_text=True)
        self.assertIn("popup-gagal", html)
        self.assertNotIn("popup-sukses", html)
        self.assertIn("Username atau password salah.", html)

    def test_tambah_divisi_id_otomatis_dan_popup_hijau(self):
        self._login()
        html = self.klien.get("/divisi/tambah").get_data(as_text=True)
        self.assertIn('value="D01"', html)
        self.assertNotIn('name="id_divisi"', html)
        r = self.klien.post("/divisi/tambah", data={"nama": "Humas", "id_divisi": "ZZZ"},
                            follow_redirects=True)
        self.assertEqual([d.id_divisi for d in self.sistem.daftar_divisi], ["D01"])
        self.assertIn("popup-sukses", r.get_data(as_text=True))
        self.klien.post("/divisi/tambah", data={"nama": "Kominfo"})
        self.assertEqual([d.id_divisi for d in self.sistem.daftar_divisi], ["D01", "D02"])

    def test_tambah_anggota_id_otomatis(self):
        self._login()
        self.klien.post("/divisi/tambah", data={"nama": "Humas"})
        self.klien.post("/anggota/tambah", data={"nama": "Budi", "id_divisi": "D01"})
        self.klien.post("/anggota/tambah", data={"nama": "Sari", "id_divisi": "D01"})
        self.assertEqual([a.id_anggota for a in self.sistem.daftar_anggota], ["A01", "A02"])

    def test_gagal_simpan_popup_merah(self):
        self._login()
        r = self.klien.post("/anggota/tambah", data={"nama": "Budi", "id_divisi": "D99"})
        html = r.get_data(as_text=True)
        self.assertIn("popup-gagal", html)
        self.assertIn("Divisi tidak ditemukan.", html)


if __name__ == "__main__":
    unittest.main()