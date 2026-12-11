from __future__ import annotations

import re
from typing import TYPE_CHECKING

import rekap as modul_rekap
from absensi import Absensi
from pengguna import Pengguna
from repositori_memori import RepositoriMemori

if TYPE_CHECKING:
    from anggota import Anggota
    from divisi import Divisi
    from kegiatan import Kegiatan
    from repositori import Repositori


class SistemHadir:
    def __init__(self, repositori: Repositori | None = None):
        self._repo = repositori if repositori is not None else RepositoriMemori()

    @property
    def daftar_kegiatan(self) -> list:
        return self._repo.semua("kegiatan")

    @property
    def daftar_divisi(self) -> list:
        return self._repo.semua("divisi")

    @property
    def daftar_anggota(self) -> list:
        return self._repo.semua("anggota")

    @property
    def daftar_absensi(self) -> list:
        return self._repo.semua("absensi")

    @property
    def daftar_pengguna(self) -> list:
        return self._repo.semua("pengguna")

    @staticmethod
    def _id_berikutnya(prefiks: str, daftar: list, nama_atribut: str) -> str:
        """Buat ID urutan berikutnya, misalnya A01, A02, ... (huruf awal tetap)."""
        pola = re.compile(rf"{prefiks}(\d+)", re.IGNORECASE)
        nomor = [
            int(cocok.group(1))
            for objek in daftar
            if (cocok := pola.fullmatch(getattr(objek, nama_atribut)))
        ]
        return f"{prefiks}{max(nomor, default=0) + 1:02d}"

    def buat_id_divisi(self) -> str:
        """ID divisi berikutnya: D01, D02, ..."""
        return self._id_berikutnya("D", self.daftar_divisi, "id_divisi")

    def buat_id_anggota(self) -> str:
        """ID anggota berikutnya: A01, A02, ..."""
        return self._id_berikutnya("A", self.daftar_anggota, "id_anggota")

    def buat_id_kegiatan(self) -> str:
        """ID kegiatan berikutnya: K01, K02, ..."""
        return self._id_berikutnya("K", self.daftar_kegiatan, "id_kegiatan")

    def tambah_kegiatan(self, kegiatan: Kegiatan) -> None:
        if kegiatan is None:
            raise ValueError("Kegiatan tidak boleh kosong.")
        if any(k.id_kegiatan == kegiatan.id_kegiatan for k in self.daftar_kegiatan):
            raise ValueError(f"ID kegiatan '{kegiatan.id_kegiatan}' sudah dipakai.")
        self._repo.tambah("kegiatan", kegiatan)

    def tambah_divisi(self, divisi: Divisi) -> None:
        if divisi is None:
            raise ValueError("Divisi tidak boleh kosong.")
        if any(d.id_divisi == divisi.id_divisi for d in self.daftar_divisi):
            raise ValueError(f"ID divisi '{divisi.id_divisi}' sudah dipakai.")
        self._repo.tambah("divisi", divisi)

    def cari_pengguna_username(self, username: str) -> Pengguna | None:
        """Cari pengguna berdasarkan username (huruf besar/kecil diabaikan).
        Mengembalikan None bila tidak ada."""
        if not isinstance(username, str):
            raise TypeError("Username harus berupa teks.")
        kunci = username.strip().casefold()
        if not kunci:
            return None
        for pengguna in self.daftar_pengguna:
            if pengguna.username.casefold() == kunci:
                return pengguna
        return None

    def tambah_pengguna(self, pengguna: Pengguna) -> Pengguna:
        """Simpan pengguna baru dan kembalikan objek yang tersimpan.
        Bila id_pengguna None, ID diisi otomatis (urutan berikutnya), sehingga
        gunakan objek hasil kembalian untuk mendapatkan ID-nya."""
        if pengguna is None:
            raise ValueError("Pengguna tidak boleh kosong.")
        if not isinstance(pengguna, Pengguna):
            raise TypeError("Pengguna harus berupa objek Pengguna.")
        if self.cari_pengguna_username(pengguna.username) is not None:
            raise ValueError(f"Username '{pengguna.username}' sudah dipakai.")
        id_pengguna = pengguna.id_pengguna
        daftar = self.daftar_pengguna
        if id_pengguna is None:
            id_pengguna = max((p.id_pengguna for p in daftar), default=0) + 1
        elif any(p.id_pengguna == id_pengguna for p in daftar):
            raise ValueError(f"ID pengguna '{id_pengguna}' sudah dipakai.")
        if id_pengguna != pengguna.id_pengguna:
            pengguna = type(pengguna)(
                id_pengguna, pengguna.nama, pengguna.username, pengguna.password_hash
            )
        self._repo.tambah("pengguna", pengguna)
        return pengguna

    def tambah_anggota(self, anggota: Anggota) -> None:
        if anggota is None:
            raise ValueError("Anggota tidak boleh kosong.")
        if anggota.divisi not in self.daftar_divisi:
            raise ValueError("Divisi anggota belum terdaftar.")
        if any(a.id_anggota == anggota.id_anggota for a in self.daftar_anggota):
            raise ValueError(f"ID anggota '{anggota.id_anggota}' sudah dipakai.")
        self._repo.tambah("anggota", anggota)
        anggota.divisi.tambah_anggota(anggota)

    def _cari_absensi(self, kegiatan: Kegiatan, anggota: Anggota):
        for absensi in self.daftar_absensi:
            if absensi.kegiatan is kegiatan and absensi.anggota is anggota:
                return absensi
        return None

    def catat_absensi(self, kegiatan: Kegiatan, anggota: Anggota, status: str) -> Absensi:
        if kegiatan not in self.daftar_kegiatan:
            raise ValueError("Kegiatan belum terdaftar.")
        if anggota not in self.daftar_anggota:
            raise ValueError("Anggota belum terdaftar.")
        absensi = self._cari_absensi(kegiatan, anggota)
        if absensi is not None:
            absensi.ubah_status(status)
            self._repo.perbarui("absensi", absensi)
            return absensi
        absensi_baru = Absensi(kegiatan, anggota, status)
        self._repo.tambah("absensi", absensi_baru)
        return absensi_baru

    def ubah_absensi(self, kegiatan: Kegiatan, anggota: Anggota, status_baru: str) -> Absensi:
        absensi = self._cari_absensi(kegiatan, anggota)
        if absensi is None:
            raise ValueError("Absensi tidak ditemukan.")
        absensi.ubah_status(status_baru)
        self._repo.perbarui("absensi", absensi)
        return absensi

    def hapus_absensi(self, kegiatan: Kegiatan, anggota: Anggota) -> None:
        absensi = self._cari_absensi(kegiatan, anggota)
        if absensi is None:
            raise ValueError("Absensi tidak ditemukan.")
        self._repo.hapus("absensi", absensi)

    def hapus_kegiatan(self, kegiatan: Kegiatan) -> None:
        if kegiatan not in self.daftar_kegiatan:
            raise ValueError("Kegiatan belum terdaftar.")
        for absensi in self.daftar_absensi:
            if absensi.kegiatan is kegiatan:
                self._repo.hapus("absensi", absensi)
        self._repo.hapus("kegiatan", kegiatan)

    def hapus_divisi(self, divisi: Divisi) -> None:
        if divisi not in self.daftar_divisi:
            raise ValueError("Divisi belum terdaftar.")
        if divisi.jumlah_anggota() > 0:
            raise ValueError("Divisi masih punya anggota, tidak bisa dihapus.")
        self._repo.hapus("divisi", divisi)

    
    def ubah_divisi(self, divisi: Divisi, nama_baru: str) -> None:
        if divisi not in self.daftar_divisi:
            raise ValueError("Divisi belum terdaftar.")
        divisi.ubah_nama(nama_baru)
        self._repo.perbarui("divisi", divisi)

    def ubah_anggota(
        self, anggota: Anggota, nama_baru: str, divisi_baru: Divisi
    ) -> None:
        if anggota not in self.daftar_anggota:
            raise ValueError("Anggota belum terdaftar.")
        if divisi_baru not in self.daftar_divisi:
            raise ValueError("Divisi belum terdaftar.")
        anggota.ubah(nama_baru, divisi_baru)
        self._repo.perbarui("anggota", anggota)

    def hapus_anggota(self, anggota: Anggota) -> None:
        if anggota not in self.daftar_anggota:
            raise ValueError("Anggota belum terdaftar.")
        for absensi in self.daftar_absensi:
            if absensi.anggota is anggota:
                self._repo.hapus("absensi", absensi)
        anggota.divisi.hapus_anggota(anggota)
        self._repo.hapus("anggota", anggota)


    def rekap_absensi(self, kegiatan: Kegiatan) -> dict:
        if kegiatan not in self.daftar_kegiatan:
            raise ValueError("Kegiatan belum terdaftar.")
        return modul_rekap.rekap_per_kegiatan(self.daftar_absensi, kegiatan)

    def rekap_per_divisi(self, kegiatan: Kegiatan = None) -> dict:
        if kegiatan is not None and kegiatan not in self.daftar_kegiatan:
            raise ValueError("Kegiatan belum terdaftar.")
        return modul_rekap.rekap_per_divisi(self.daftar_absensi, kegiatan)


if __name__ == "__main__":
    from datetime import date

    from anggota import Anggota
    from divisi import Divisi
    from kegiatan import EventHima, RapatPleno

    sistem = SistemHadir()
    humas = Divisi("D01", "Divisi Humas")
    pendidikan = Divisi("D02", "Divisi Pendidikan")
    sistem.tambah_divisi(humas)
    sistem.tambah_divisi(pendidikan)

    budi = Anggota("A01", "Budi", humas)
    sari = Anggota("A02", "Sari", pendidikan)
    sistem.tambah_anggota(budi)
    sistem.tambah_anggota(sari)
    assert humas.jumlah_anggota() == 1
    assert pendidikan.jumlah_anggota() == 1

    seminar = EventHima("K01", "Seminar Nasional", date(2026, 5, 10), "2026", "Seminar")
    pleno = RapatPleno("K02", "Rapat Pleno 1", date(2026, 5, 20), "2026", 1)
    sistem.tambah_kegiatan(seminar)
    sistem.tambah_kegiatan(pleno)

    assert sistem.rekap_per_divisi() == {}
    assert sistem.rekap_absensi(seminar)["daftar"] == []

    sistem.catat_absensi(seminar, budi, "Alpa")
    sistem.catat_absensi(seminar, budi, "Izin")
    sistem.catat_absensi(seminar, sari, "Hadir")
    assert len(sistem.daftar_absensi) == 2

    rekap = sistem.rekap_absensi(seminar)
    assert rekap["daftar"] == [("Budi", "Izin"), ("Sari", "Hadir")]
    assert rekap["jumlah"] == {"Hadir": 1, "Izin": 1, "Sakit": 0, "Alpa": 0}
    assert sum(rekap["jumlah"].values()) == len(rekap["daftar"])
    print(rekap)

    try:
        sistem.catat_absensi(seminar, budi, "Telat")
    except ValueError as e:
        print(f"OK ditolak: {e}")
    else:
        raise AssertionError("Status 'Telat' seharusnya ditolak")
    assert budi and sistem.rekap_absensi(seminar)["jumlah"]["Izin"] == 1

    sistem.catat_absensi(pleno, budi, "Hadir")
    per_divisi = sistem.rekap_per_divisi()
    assert per_divisi["Divisi Humas"] == {"Hadir": 1, "Izin": 1, "Sakit": 0, "Alpa": 0}
    assert per_divisi["Divisi Pendidikan"] == {"Hadir": 1, "Izin": 0, "Sakit": 0, "Alpa": 0}
    assert sistem.rekap_per_divisi(pleno) == {
        "Divisi Humas": {"Hadir": 1, "Izin": 0, "Sakit": 0, "Alpa": 0}
    }
    print(per_divisi)

    kasus_salah = [
        ("ID divisi kembar", lambda: sistem.tambah_divisi(Divisi("D01", "Lain"))),
        ("ID kegiatan kembar", lambda: sistem.tambah_kegiatan(
            EventHima("K01", "Lain", date(2026, 1, 1), "2026", "Seminar"))),
        ("ID anggota kembar", lambda: sistem.tambah_anggota(Anggota("A01", "Lain", humas))),
        ("Divisi belum terdaftar", lambda: sistem.tambah_anggota(
            Anggota("A09", "Tono", Divisi("D09", "Divisi Baru")))),
        ("Kegiatan belum terdaftar", lambda: sistem.catat_absensi(
            EventHima("K99", "X", date(2026, 1, 1), "2026", "Seminar"), budi, "Hadir")),
        ("Anggota belum terdaftar", lambda: sistem.catat_absensi(
            seminar, Anggota("A99", "X", humas), "Hadir")),
    ]
    for label, aksi in kasus_salah:
        try:
            aksi()
        except ValueError as e:
            print(f"OK ditolak ({label}): {e}")
        else:
            raise AssertionError(f"{label} seharusnya ditolak")

    salinan = sistem.daftar_anggota
    salinan.clear()
    assert len(sistem.daftar_anggota) == 2

    sistem.ubah_absensi(seminar, budi, "Sakit")
    assert sistem.rekap_absensi(seminar)["jumlah"]["Sakit"] == 1

    sistem.hapus_absensi(seminar, budi)
    assert sistem.rekap_absensi(seminar)["daftar"] == [("Sari", "Hadir")]

    try:
        sistem.hapus_absensi(seminar, budi)
    except ValueError as e:
        print(f"OK ditolak (absensi sudah dihapus): {e}")
    else:
        raise AssertionError("Hapus absensi yang tidak ada seharusnya ditolak")

    try:
        sistem.hapus_divisi(humas)
    except ValueError as e:
        print(f"OK ditolak (divisi berisi anggota): {e}")
    else:
        raise AssertionError("Divisi berisi anggota seharusnya tidak bisa dihapus")

    sistem.hapus_kegiatan(pleno)
    assert pleno not in sistem.daftar_kegiatan
    assert all(a.kegiatan is not pleno for a in sistem.daftar_absensi)

    from pengguna import Admin, Pengurus

    admin = sistem.tambah_pengguna(Admin(None, "Admin", "admin", "hash-admin"))
    pengurus = sistem.tambah_pengguna(Pengurus(None, "Sari", "sari", "hash-sari"))
    assert (admin.id_pengguna, pengurus.id_pengguna) == (1, 2)
    assert sistem.cari_pengguna_username("ADMIN") is admin
    assert sistem.cari_pengguna_username("tidak-ada") is None
    assert [p.peran for p in sistem.daftar_pengguna] == ["admin", "pengurus"]
    try:
        sistem.tambah_pengguna(Pengurus(None, "Admin Palsu", "Admin", "hash-lain"))
    except ValueError as e:
        print(f"OK ditolak (username kembar): {e}")
    else:
        raise AssertionError("Username kembar seharusnya ditolak")
    assert len(sistem.daftar_pengguna) == 2

    print("Semua uji sistem_hadir.py lolos.")