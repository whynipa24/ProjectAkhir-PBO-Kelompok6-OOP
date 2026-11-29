from __future__ import annotations

from typing import TYPE_CHECKING

from absensi import Absensi

if TYPE_CHECKING:
    from anggota import Anggota
    from divisi import Divisi
    from kegiatan import Kegiatan


class SistemHadir:
    def __init__(self):
        self._daftar_kegiatan: list[Kegiatan] = []
        self._daftar_divisi: list[Divisi] = []
        self._daftar_anggota: list[Anggota] = []
        self._daftar_absensi: list[Absensi] = []

    @property
    def daftar_kegiatan(self) -> list:
        return list(self._daftar_kegiatan)

    @property
    def daftar_divisi(self) -> list:
        return list(self._daftar_divisi)

    @property
    def daftar_anggota(self) -> list:
        return list(self._daftar_anggota)

    @property
    def daftar_absensi(self) -> list:
        return list(self._daftar_absensi)

    def tambah_kegiatan(self, kegiatan: Kegiatan) -> None:
        if kegiatan is None:
            raise ValueError("Kegiatan tidak boleh kosong.")
        if any(k.id_kegiatan == kegiatan.id_kegiatan for k in self._daftar_kegiatan):
            raise ValueError(f"ID kegiatan '{kegiatan.id_kegiatan}' sudah dipakai.")
        self._daftar_kegiatan.append(kegiatan)

    def tambah_divisi(self, divisi: Divisi) -> None:
        if divisi is None:
            raise ValueError("Divisi tidak boleh kosong.")
        if any(d.id_divisi == divisi.id_divisi for d in self._daftar_divisi):
            raise ValueError(f"ID divisi '{divisi.id_divisi}' sudah dipakai.")
        self._daftar_divisi.append(divisi)

    def tambah_anggota(self, anggota: Anggota) -> None:
        if anggota is None:
            raise ValueError("Anggota tidak boleh kosong.")
        if anggota.divisi not in self._daftar_divisi:
            raise ValueError("Divisi anggota belum terdaftar.")
        if any(a.id_anggota == anggota.id_anggota for a in self._daftar_anggota):
            raise ValueError(f"ID anggota '{anggota.id_anggota}' sudah dipakai.")
        self._daftar_anggota.append(anggota)
        anggota.divisi.tambah_anggota(anggota)

    def catat_absensi(self, kegiatan: Kegiatan, anggota: Anggota, status: str) -> Absensi:
        if kegiatan not in self._daftar_kegiatan:
            raise ValueError("Kegiatan belum terdaftar.")
        if anggota not in self._daftar_anggota:
            raise ValueError("Anggota belum terdaftar.")
        for absensi in self._daftar_absensi:
            if absensi.kegiatan is kegiatan and absensi.anggota is anggota:
                absensi.ubah_status(status)
                return absensi
        absensi_baru = Absensi(kegiatan, anggota, status)
        self._daftar_absensi.append(absensi_baru)
        return absensi_baru

    def rekap_absensi(self, kegiatan: Kegiatan) -> dict:
        if kegiatan not in self._daftar_kegiatan:
            raise ValueError("Kegiatan belum terdaftar.")
        daftar = []
        jumlah = {status: 0 for status in Absensi.STATUS_VALID}
        for absensi in self._daftar_absensi:
            if absensi.kegiatan is kegiatan:
                daftar.append((absensi.anggota.nama, absensi.status))
                jumlah[absensi.status] += 1
        return {"daftar": daftar, "jumlah": jumlah}

    def rekap_per_divisi(self, kegiatan: Kegiatan = None) -> dict:
        if kegiatan is not None and kegiatan not in self._daftar_kegiatan:
            raise ValueError("Kegiatan belum terdaftar.")
        hasil = {}
        for absensi in self._daftar_absensi:
            if kegiatan is not None and absensi.kegiatan is not kegiatan:
                continue
            nama_divisi = absensi.anggota.divisi.nama_divisi
            if nama_divisi not in hasil:
                hasil[nama_divisi] = {status: 0 for status in Absensi.STATUS_VALID}
            hasil[nama_divisi][absensi.status] += 1
        return hasil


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

    print("Semua uji sistem_hadir.py lolos.")
