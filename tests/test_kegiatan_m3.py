"""Tes M3 bagian Wishes: logika kegiatan + route web kegiatan.

Jalankan dari folder utama:  python -m unittest discover -v

Tes yang butuh fitur milik teman yang belum ada di main (hapus_anggota,
ubah_anggota, auth.py) otomatis DILEWATI (skip) dan akan aktif sendiri
setelah fiturnya masuk. Jumlah yang dilewati harus dicatat jujur di laporan.
"""
import importlib
import os
import sys
import types
import unittest
from datetime import date
from functools import wraps

RAIS = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if RAIS not in sys.path:
    sys.path.insert(0, RAIS)

from anggota import Anggota
from divisi import Divisi
from kegiatan import EventHima, RapatPleno
from repositori_memori import RepositoriMemori
from repositori_sqlite import RepositoriSQLite
from sistem_hadir import SistemHadir


# ---------------------------------------------------------------------------
# Tes logika (dijalankan ke RepositoriMemori DAN RepositoriSQLite)
# ---------------------------------------------------------------------------
class TesLogikaKegiatan:
    def buat_repo(self):
        raise NotImplementedError

    def setUp(self):
        self.sistem = SistemHadir(self.buat_repo())
        self.kominfo = Divisi("D01", "Kominfo")
        self.sistem.tambah_divisi(self.kominfo)
        self.ariq = Anggota("A01", "Ariq", self.kominfo)
        self.sistem.tambah_anggota(self.ariq)
        self.seminar = EventHima("K01", "Seminar", date(2026, 11, 14), "2026/2027", "Seminar")
        self.sistem.tambah_kegiatan(self.seminar)
        self.sistem.catat_absensi(self.seminar, self.ariq, "Hadir")

    # T01
    def test_hapus_divisi_berisi_anggota_ditolak(self):
        with self.assertRaises(ValueError):
            self.sistem.hapus_divisi(self.kominfo)
        self.assertIn(self.kominfo, self.sistem.daftar_divisi)

    # T02
    def test_hapus_kegiatan_menghapus_absensinya(self):
        self.assertEqual(len(self.sistem.daftar_absensi), 1)
        self.sistem.hapus_kegiatan(self.seminar)
        self.assertEqual(self.sistem.daftar_absensi, [])
        self.assertEqual(self.sistem.daftar_kegiatan, [])

    # T03 (fitur milik Ariq, belum ada di main)
    @unittest.skipUnless(hasattr(SistemHadir, "hapus_anggota"), "hapus_anggota belum ada di SistemHadir")
    def test_hapus_anggota_menghapus_absensinya(self):
        self.sistem.hapus_anggota(self.ariq)
        self.assertEqual(self.sistem.daftar_absensi, [])

    # T04 (fitur milik Ariq, belum ada di main)
    @unittest.skipUnless(hasattr(SistemHadir, "ubah_anggota"), "ubah_anggota belum ada di SistemHadir")
    def test_ubah_anggota_ke_divisi_tak_terdaftar_ditolak(self):
        luar = Divisi("D99", "Tidak Terdaftar")
        with self.assertRaises(ValueError):
            self.sistem.ubah_anggota(self.ariq, "Ariq", luar)

    # T05
    def test_satu_pasangan_tetap_satu_catatan(self):
        self.sistem.catat_absensi(self.seminar, self.ariq, "Izin")
        self.sistem.catat_absensi(self.seminar, self.ariq, "Sakit")
        self.assertEqual(len(self.sistem.daftar_absensi), 1)
        self.assertEqual(self.sistem.daftar_absensi[0].status, "Sakit")

    # T07
    def test_ubah_kegiatan_valid_jenis_tetap_dan_tersimpan(self):
        jenis_awal = type(self.seminar)
        self.seminar.ubah("Seminar Baru", date(2026, 12, 1), "2027/2028", kategori_event="Workshop")
        self.sistem._repo.perbarui("kegiatan", self.seminar)
        k = self.sistem.daftar_kegiatan[0]
        self.assertEqual((k.nama, k.periode, k.kategori_event), ("Seminar Baru", "2027/2028", "Workshop"))
        self.assertIs(type(k), jenis_awal)
        self.assertEqual(k.id_kegiatan, "K01")

    # T08
    def test_ubah_kegiatan_nama_kosong_ditolak_data_lama_utuh(self):
        with self.assertRaises(ValueError):
            self.seminar.ubah("   ", date(2026, 12, 1), "2027/2028")
        self.assertEqual(self.seminar.nama, "Seminar")
        self.assertEqual(self.seminar.periode, "2026/2027")

    def test_ubah_kegiatan_tanggal_bukan_date_ditolak(self):
        with self.assertRaises(TypeError):
            self.seminar.ubah("Seminar", "2026-12-01", "2026/2027")
        self.assertEqual(self.seminar.tanggal, date(2026, 11, 14))

    def test_ubah_pleno_urutan_tidak_valid_ditolak(self):
        pleno = RapatPleno("K02", "Pleno", date(2026, 12, 2), "2026/2027", 1)
        with self.assertRaises(ValueError):
            pleno.ubah("Pleno", date(2026, 12, 2), "2026/2027", urutan_pleno=0)
        self.assertEqual(pleno.urutan_pleno, 1)
        pleno.ubah("Pleno", date(2026, 12, 2), "2026/2027", urutan_pleno=3)
        self.assertEqual(pleno.urutan_pleno, 3)

    # T09
    def test_rekap_selalu_empat_status_berurutan(self):
        rekap = self.sistem.rekap_absensi(self.seminar)
        self.assertEqual(list(rekap["jumlah"].keys()), ["Hadir", "Izin", "Sakit", "Alpa"])
        self.assertEqual(rekap["jumlah"]["Hadir"], 1)


class TesLogikaMemori(TesLogikaKegiatan, unittest.TestCase):
    def buat_repo(self):
        return RepositoriMemori()


class TesLogikaSQLite(TesLogikaKegiatan, unittest.TestCase):
    def buat_repo(self):
        return RepositoriSQLite(":memory:")


# T06 (auth.py milik Wahyuni belum ada di main)
class TesLogin(unittest.TestCase):
    def test_login_salah_ditolak(self):
        try:
            from auth import masuk
        except ImportError:
            self.skipTest("auth.py belum ada di repositori")
        sistem = SistemHadir(RepositoriMemori())
        with self.assertRaises(ValueError) as konteks:
            masuk(sistem, "admin", "salah")
        self.assertEqual(str(konteks.exception), "Username atau password salah.")


# ---------------------------------------------------------------------------
# Tes route web kegiatan.
# auth.py asli belum ada, jadi route diuji dengan auth tiruan yang meniru aturan
# kontrak: belum login -> redirect /login, bukan admin -> 403.
# ---------------------------------------------------------------------------
def _muat_blueprint_kegiatan():
    from flask import abort, redirect, session

    tiruan = types.ModuleType("auth")

    def login_required(f):
        @wraps(f)
        def bungkus(*a, **k):
            if not session.get("peran"):
                return redirect("/login")
            return f(*a, **k)
        return bungkus

    def admin_required(f):
        @wraps(f)
        def bungkus(*a, **k):
            if not session.get("peran"):
                return redirect("/login")
            if session["peran"] != "admin":
                abort(403)
            return f(*a, **k)
        return bungkus

    tiruan.login_required, tiruan.admin_required = login_required, admin_required
    auth_asli = sys.modules.get("auth")
    route_lama = sys.modules.pop("web.routes.kegiatan", None)
    sys.modules["auth"] = tiruan
    try:
        modul = importlib.import_module("web.routes.kegiatan")
    finally:
        if auth_asli is not None:
            sys.modules["auth"] = auth_asli
        else:
            sys.modules.pop("auth", None)
        sys.modules.pop("web.routes.kegiatan", None)
        if route_lama is not None:
            sys.modules["web.routes.kegiatan"] = route_lama
    return modul.kegiatan_bp


def _buat_app(sistem, bp):
    from flask import Blueprint, Flask, redirect, session

    app = Flask("uji_web",
                template_folder=os.path.join(RAIS, "web", "templates"),
                static_folder=os.path.join(RAIS, "web", "static"))
    app.secret_key = "uji"
    app.config.update(TESTING=True, SISTEM=sistem)

    class Pengguna:
        def __init__(self, peran):
            self.username, self.peran = peran, peran.capitalize()

        def boleh_kelola(self):
            return self.peran == "Admin"

    @app.context_processor
    def _ctx():
        peran = session.get("peran")
        return {"pengguna": Pengguna(peran) if peran else None}

    # endpoint tiruan milik teman, hanya supaya base.html bisa dirender
    def titik(nama, daftar):
        b = Blueprint(nama, nama)
        for fungsi, url in daftar:
            b.add_url_rule(url, fungsi, lambda **kw: redirect("/"), methods=["GET", "POST"])
        return b

    app.register_blueprint(titik("auth", [("login", "/login"), ("logout", "/logout")]))
    app.register_blueprint(titik("divisi_anggota", [
        ("daftar_divisi", "/divisi"), ("tambah_divisi", "/divisi/tambah"),
        ("ubah_divisi", "/divisi/<id>/ubah"), ("hapus_divisi", "/divisi/<id>/hapus"),
        ("daftar_anggota", "/anggota"), ("tambah_anggota", "/anggota/tambah"),
        ("ubah_anggota", "/anggota/<id>/ubah"), ("hapus_anggota", "/anggota/<id>/hapus")]))
    app.register_blueprint(titik("absensi_rekap", [
        ("absensi", "/absensi"), ("hapus_absensi", "/absensi/<id_kegiatan>/<id_anggota>/hapus"),
        ("rekap_kegiatan", "/rekap/kegiatan/<id>"), ("rekap_divisi", "/rekap/divisi")]))
    app.add_url_rule("/", "beranda", lambda: "beranda")
    app.register_blueprint(bp)
    return app


class TesWebKegiatan(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            import flask  # noqa: F401
        except ImportError:
            raise unittest.SkipTest("Flask belum terpasang (pip install -r requirements.txt)")
        cls.bp = _muat_blueprint_kegiatan()

    def setUp(self):
        self.sistem = SistemHadir(RepositoriMemori())
        kominfo = Divisi("D01", "Kominfo")
        self.sistem.tambah_divisi(kominfo)
        self.sistem.tambah_anggota(Anggota("A01", "Ariq", kominfo))
        self.event = EventHima("K01", "Seminar", date(2026, 11, 14), "2026/2027", "Seminar")
        self.sistem.tambah_kegiatan(self.event)
        self.sistem.catat_absensi(self.event, self.sistem.daftar_anggota[0], "Hadir")
        self.app = _buat_app(self.sistem, self.bp)
        self.klien = self.app.test_client()

    def _login(self, peran):
        with self.klien.session_transaction() as s:
            s["peran"] = peran

    # T10
    def test_pengurus_tidak_bisa_hapus_403(self):
        self._login("pengurus")
        self.assertEqual(self.klien.post("/kegiatan/K01/hapus").status_code, 403)
        self.assertEqual(len(self.sistem.daftar_kegiatan), 1)

    # T11
    def test_belum_login_diarahkan_ke_login(self):
        r = self.klien.get("/kegiatan")
        self.assertEqual(r.status_code, 302)
        self.assertIn("/login", r.headers["Location"])

    # T12
    def test_admin_bisa_hapus_kegiatan_dan_absensinya(self):
        self._login("admin")
        r = self.klien.post("/kegiatan/K01/hapus")
        self.assertEqual(r.status_code, 302)
        self.assertEqual(self.sistem.daftar_kegiatan, [])
        self.assertEqual(self.sistem.daftar_absensi, [])

    # T13
    def test_hapus_lewat_get_tidak_diizinkan(self):
        self._login("admin")
        self.assertEqual(self.klien.get("/kegiatan/K01/hapus").status_code, 405)
        self.assertEqual(len(self.sistem.daftar_kegiatan), 1)

    def test_halaman_daftar_detail_dan_form_tampil(self):
        self._login("pengurus")
        for url in ("/kegiatan", "/kegiatan/K01"):
            r = self.klien.get(url)
            self.assertEqual(r.status_code, 200, url)
            self.assertIn("Seminar", r.get_data(as_text=True))
        self._login("admin")
        self.assertEqual(self.klien.get("/kegiatan/tambah").status_code, 200)
        self.assertEqual(self.klien.get("/kegiatan/K01/ubah").status_code, 200)

    def test_pengurus_tidak_melihat_tombol_kelola(self):
        self._login("pengurus")
        html = self.klien.get("/kegiatan").get_data(as_text=True)
        self.assertNotIn("Tambah Kegiatan", html)
        self.assertNotIn("/hapus", html)

    def test_tambah_event_hima_lewat_form(self):
        self._login("admin")
        r = self.klien.post("/kegiatan/tambah", data={
            "jenis": "EventHima", "id_kegiatan": "K02", "nama": "Lomba",
            "tanggal": "2026-12-05", "periode": "2026/2027", "kategori_event": "Lomba"})
        self.assertEqual(r.status_code, 302)
        baru = self.sistem.daftar_kegiatan[-1]
        self.assertIsInstance(baru, EventHima)
        self.assertEqual((baru.id_kegiatan, baru.kategori_event), ("K02", "Lomba"))

    def test_tambah_rapat_pleno_lewat_form(self):
        self._login("admin")
        r = self.klien.post("/kegiatan/tambah", data={
            "jenis": "RapatPleno", "id_kegiatan": "K03", "nama": "Pleno 2",
            "tanggal": "2026-12-06", "periode": "2026/2027", "urutan_pleno": "2"})
        self.assertEqual(r.status_code, 302)
        baru = self.sistem.daftar_kegiatan[-1]
        self.assertIsInstance(baru, RapatPleno)
        self.assertEqual(baru.urutan_pleno, 2)

    def test_tambah_ditolak_tampil_pesan_dan_isian_tetap(self):
        self._login("admin")
        for data, pesan in [
            ({"jenis": "EventHima", "id_kegiatan": "K01", "nama": "Dobel", "tanggal": "2026-12-05",
              "periode": "2026/2027", "kategori_event": "Seminar"}, "sudah dipakai"),
            ({"jenis": "RapatPleno", "id_kegiatan": "K09", "nama": "Pleno", "tanggal": "2026-12-05",
              "periode": "2026/2027", "urutan_pleno": "0"}, "bilangan bulat"),
            ({"jenis": "EventHima", "id_kegiatan": "K09", "nama": "X", "tanggal": "",
              "periode": "2026/2027", "kategori_event": "Seminar"}, "Tanggal tidak valid"),
            ({"jenis": "", "id_kegiatan": "K09", "nama": "X", "tanggal": "2026-12-05",
              "periode": "2026/2027"}, "Pilih jenis"),
        ]:
            r = self.klien.post("/kegiatan/tambah", data=data)
            self.assertEqual(r.status_code, 200)
            self.assertIn(pesan, r.get_data(as_text=True))
        self.assertEqual(len(self.sistem.daftar_kegiatan), 1)

    def test_ubah_kegiatan_lewat_form_dan_nama_kosong_ditolak(self):
        self._login("admin")
        r = self.klien.post("/kegiatan/K01/ubah", data={
            "nama": "Seminar Baru", "tanggal": "2026-12-01", "periode": "2027/2028",
            "kategori_event": "Workshop"})
        self.assertEqual(r.status_code, 302)
        k = self.sistem.daftar_kegiatan[0]
        self.assertEqual((k.nama, k.periode, k.kategori_event), ("Seminar Baru", "2027/2028", "Workshop"))
        r = self.klien.post("/kegiatan/K01/ubah", data={
            "nama": "  ", "tanggal": "2026-12-01", "periode": "2027/2028", "kategori_event": "Workshop"})
        self.assertEqual(r.status_code, 200)
        self.assertIn("Nama kegiatan tidak boleh kosong", r.get_data(as_text=True))
        self.assertEqual(self.sistem.daftar_kegiatan[0].nama, "Seminar Baru")

    def test_kegiatan_tidak_ada_diarahkan_dengan_pesan(self):
        self._login("admin")
        r = self.klien.get("/kegiatan/K99", follow_redirects=True)
        self.assertEqual(r.status_code, 200)
        self.assertIn("tidak ditemukan", r.get_data(as_text=True))


if __name__ == "__main__":
    unittest.main()
