from __future__ import annotations

import sqlite3
from datetime import date

from absensi import Absensi
from anggota import Anggota
from divisi import Divisi
from kegiatan import EventHima, RapatPleno
from repositori import Repositori


class RepositoriSQLite(Repositori):
    """Menyimpan data di file SQLite, tetap ada setelah program ditutup.

    Objek yang sudah dimuat disimpan di self._cache supaya objek yang sama
    selalu dikembalikan (SistemHadir membandingkan objek dengan 'is').
    """

    def __init__(self, path_db: str = ":memory:"):
        self._conn = sqlite3.connect(path_db)
        self._buat_tabel()
        self._cache = {nama: [] for nama in self.KOLEKSI_VALID}
        self._muat_semua()

    # ---------- skema ----------
    def _buat_tabel(self) -> None:
        self._conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS divisi (
                id TEXT PRIMARY KEY, nama TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS anggota (
                id TEXT PRIMARY KEY, nama TEXT NOT NULL, id_divisi TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS kegiatan (
                id TEXT PRIMARY KEY, jenis TEXT NOT NULL, nama TEXT NOT NULL,
                tanggal TEXT NOT NULL, periode TEXT NOT NULL, tambahan TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS absensi (
                id_kegiatan TEXT NOT NULL, id_anggota TEXT NOT NULL,
                status TEXT NOT NULL, PRIMARY KEY (id_kegiatan, id_anggota));
            """
        )
        self._conn.commit()

    # ---------- baca dari database ke objek ----------
    def _muat_semua(self) -> None:
        c = self._conn
        divisi = {i: Divisi(i, n) for i, n in c.execute("SELECT id, nama FROM divisi")}
        anggota = {}
        for i, n, d in c.execute("SELECT id, nama, id_divisi FROM anggota"):
            anggota[i] = Anggota(i, n, divisi[d])
            divisi[d].tambah_anggota(anggota[i])
        kegiatan = {}
        for i, jenis, n, tgl, per, tmb in c.execute(
            "SELECT id, jenis, nama, tanggal, periode, tambahan FROM kegiatan"
        ):
            tgl = date.fromisoformat(tgl)
            if jenis == "EventHima":
                kegiatan[i] = EventHima(i, n, tgl, per, tmb)
            else:
                kegiatan[i] = RapatPleno(i, n, tgl, per, int(tmb))
        absensi = [
            Absensi(kegiatan[k], anggota[a], s)
            for k, a, s in c.execute("SELECT id_kegiatan, id_anggota, status FROM absensi")
        ]
        self._cache["divisi"] = list(divisi.values())
        self._cache["anggota"] = list(anggota.values())
        self._cache["kegiatan"] = list(kegiatan.values())
        self._cache["absensi"] = absensi

    # ---------- aturan Repositori ----------
    def semua(self, koleksi: str) -> list:
        self.cek_koleksi(koleksi)
        return list(self._cache[koleksi])

    def tambah(self, koleksi: str, objek) -> None:
        self.cek_koleksi(koleksi)
        self._tulis(koleksi, objek)
        self._cache[koleksi].append(objek)
        self._conn.commit()

    def hapus(self, koleksi: str, objek) -> None:
        self.cek_koleksi(koleksi)
        if not any(o is objek for o in self._cache[koleksi]):
            raise ValueError("Data tidak ditemukan.")
        self._hapus_baris(koleksi, objek)
        self._cache[koleksi] = [o for o in self._cache[koleksi] if o is not objek]
        self._conn.commit()

    def perbarui(self, koleksi: str, objek) -> None:
        self.cek_koleksi(koleksi)
        if not any(o is objek for o in self._cache[koleksi]):
            raise ValueError("Data tidak ditemukan.")
        self._tulis(koleksi, objek)
        self._conn.commit()

    def tutup(self) -> None:
        self._conn.close()

    # ---------- objek <-> baris tabel ----------
    def _tulis(self, koleksi: str, o) -> None:
        sql = {
            "divisi": ("INSERT OR REPLACE INTO divisi VALUES (?, ?)",
                       lambda: (o.id_divisi, o.nama_divisi)),
            "anggota": ("INSERT OR REPLACE INTO anggota VALUES (?, ?, ?)",
                        lambda: (o.id_anggota, o.nama, o.divisi.id_divisi)),
            "kegiatan": ("INSERT OR REPLACE INTO kegiatan VALUES (?, ?, ?, ?, ?, ?)",
                         lambda: self._baris_kegiatan(o)),
            "absensi": ("INSERT OR REPLACE INTO absensi VALUES (?, ?, ?)",
                        lambda: (o.kegiatan.id_kegiatan, o.anggota.id_anggota, o.status)),
        }[koleksi]
        self._conn.execute(sql[0], sql[1]())

    @staticmethod
    def _baris_kegiatan(k) -> tuple:
        if isinstance(k, EventHima):
            jenis, tambahan = "EventHima", k._kategori_event
        else:
            jenis, tambahan = "RapatPleno", str(k._urutan_pleno)
        return (k.id_kegiatan, jenis, k.nama, k.tanggal.isoformat(), k.periode, tambahan)

    def _hapus_baris(self, koleksi: str, o) -> None:
        if koleksi == "absensi":
            self._conn.execute(
                "DELETE FROM absensi WHERE id_kegiatan=? AND id_anggota=?",
                (o.kegiatan.id_kegiatan, o.anggota.id_anggota))
        else:
            kolom = {"divisi": o.id_divisi if koleksi == "divisi" else None,
                     "anggota": o.id_anggota if koleksi == "anggota" else None,
                     "kegiatan": o.id_kegiatan if koleksi == "kegiatan" else None}[koleksi]
            self._conn.execute(f"DELETE FROM {koleksi} WHERE id=?", (kolom,))

