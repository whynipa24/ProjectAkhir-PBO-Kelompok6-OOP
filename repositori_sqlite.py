from __future__ import annotations

import sqlite3
from datetime import date
from typing import ClassVar

from absensi import Absensi
from anggota import Anggota
from divisi import Divisi
from kegiatan import EventHima, RapatPleno
from pengguna import Admin, Pengguna, Pengurus
from repositori import Repositori


class RepositoriSQLite(Repositori):
    """Menyimpan data di file SQLite, tetap ada setelah program ditutup.

    Objek yang sudah dimuat disimpan di self._cache supaya objek yang sama
    selalu dikembalikan (SistemHadir membandingkan objek dengan 'is').
    """

    KELAS_PERAN: ClassVar[dict[str, type[Pengguna]]] = {
        Pengguna.PERAN: Pengguna,
        Pengurus.PERAN: Pengurus,
        Admin.PERAN: Admin,
    }

    def __init__(self, path_db: str = ":memory:"):
        # check_same_thread=False: Flask (mode debug) membuat objek di satu thread
        # lalu melayani request di thread lain. Aman karena server berjalan
        # dengan threaded=False, jadi akses ke database selalu bergantian.
        self._conn = sqlite3.connect(path_db, check_same_thread=False)
        try:
            self._buat_tabel()
            self._cache = {nama: [] for nama in self.KOLEKSI_VALID}
            self._muat_semua()
        except Exception:
            self._conn.close()
            raise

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
            CREATE TABLE IF NOT EXISTS pengguna (
                id_pengguna INTEGER PRIMARY KEY,
                nama TEXT NOT NULL,
                username TEXT NOT NULL UNIQUE COLLATE NOCASE,
                password_hash TEXT NOT NULL,
                peran TEXT NOT NULL);
            """
        )
        self._conn.commit()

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
        pengguna = []
        for i, n, u, h, p in c.execute(
            "SELECT id_pengguna, nama, username, password_hash, peran "
            "FROM pengguna ORDER BY id_pengguna"
        ):
            kelas = self.KELAS_PERAN.get(p)
            if kelas is None:
                raise ValueError(f"Peran pengguna '{p}' tidak dikenal.")
            pengguna.append(kelas(i, n, u, h))
        self._cache["divisi"] = list(divisi.values())
        self._cache["anggota"] = list(anggota.values())
        self._cache["kegiatan"] = list(kegiatan.values())
        self._cache["absensi"] = absensi
        self._cache["pengguna"] = pengguna

    def semua(self, koleksi: str) -> list:
        self.cek_koleksi(koleksi)
        return list(self._cache[koleksi])

    def tambah(self, koleksi: str, objek) -> None:
        self.cek_koleksi(koleksi)
        try:
            self._tulis(koleksi, objek, baru=True)
        except sqlite3.IntegrityError as e:
            self._conn.rollback()
            raise ValueError("Data bentrok: ID atau nilai uniknya sudah dipakai.") from e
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
        self._tulis(koleksi, objek, baru=False)
        self._conn.commit()

    def tutup(self) -> None:
        self._conn.close()

    def _tulis(self, koleksi: str, o, baru: bool) -> None:
        if koleksi == "pengguna" and o.id_pengguna is None:
            raise ValueError("ID pengguna belum ditetapkan.")
        sql = {
            "divisi": ("INSERT OR REPLACE INTO divisi VALUES (?, ?)",
                       lambda: (o.id_divisi, o.nama_divisi)),
            "anggota": ("INSERT OR REPLACE INTO anggota VALUES (?, ?, ?)",
                        lambda: (o.id_anggota, o.nama, o.divisi.id_divisi)),
            "kegiatan": ("INSERT OR REPLACE INTO kegiatan VALUES (?, ?, ?, ?, ?, ?)",
                         lambda: self._baris_kegiatan(o)),
            "absensi": ("INSERT OR REPLACE INTO absensi VALUES (?, ?, ?)",
                        lambda: (o.kegiatan.id_kegiatan, o.anggota.id_anggota, o.status)),
            "pengguna": (
                "INSERT INTO pengguna VALUES (?, ?, ?, ?, ?)" if baru else
                "UPDATE pengguna SET nama=?, username=?, password_hash=?, peran=? "
                "WHERE id_pengguna=?",
                lambda: (o.id_pengguna, o.nama, o.username, o.password_hash, o.peran) if baru
                else (o.nama, o.username, o.password_hash, o.peran, o.id_pengguna)),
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
            return
        kolom, nilai = {
            "divisi": ("id", lambda: o.id_divisi),
            "anggota": ("id", lambda: o.id_anggota),
            "kegiatan": ("id", lambda: o.id_kegiatan),
            "pengguna": ("id_pengguna", lambda: o.id_pengguna),
        }[koleksi]
        self._conn.execute(f"DELETE FROM {koleksi} WHERE {kolom}=?", (nilai(),))