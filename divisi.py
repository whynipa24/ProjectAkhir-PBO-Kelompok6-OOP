from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from anggota import Anggota


class Divisi:
    def __init__(self, id_divisi: str, nama_divisi: str):
        if not id_divisi or not nama_divisi:
            raise ValueError("ID dan nama divisi tidak boleh kosong.")
        self._id_divisi = id_divisi
        self._nama_divisi = nama_divisi
        self._daftar_anggota: list[Anggota] = []

    @property
    def id_divisi(self) -> str:
        return self._id_divisi

    @property
    def nama_divisi(self) -> str:
        return self._nama_divisi

    def ubah_nama(self, nama_baru: str) -> None:
        if not isinstance(nama_baru, str):
            raise TypeError("Nama divisi harus berupa teks.")

        nama_baru = nama_baru.strip()

        if not nama_baru:
            raise ValueError("Nama divisi tidak boleh kosong.")

        self._nama_divisi = nama_baru

    @property
    def daftar_anggota(self) -> tuple:
        return tuple(self._daftar_anggota)

    def tambah_anggota(self, anggota: Anggota) -> None:
        if anggota is None:
            raise ValueError("Anggota tidak boleh kosong.")
        if anggota not in self._daftar_anggota:
            self._daftar_anggota.append(anggota)

    def hapus_anggota(self, anggota: Anggota) -> None:
        if anggota in self._daftar_anggota:
            self._daftar_anggota.remove(anggota)

    def jumlah_anggota(self) -> int:
        return len(self._daftar_anggota)

    def info(self) -> str:
        return f"[{self._id_divisi}] {self._nama_divisi} - {self.jumlah_anggota()} anggota"