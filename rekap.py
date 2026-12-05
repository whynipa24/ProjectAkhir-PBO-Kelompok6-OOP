from __future__ import annotations

from absensi import Absensi


def rekap_per_kegiatan(daftar_absensi: list, kegiatan) -> dict:
    daftar = []
    jumlah = {status: 0 for status in Absensi.STATUS_VALID}
    for absensi in daftar_absensi:
        if absensi.kegiatan is kegiatan:
            daftar.append((absensi.anggota.nama, absensi.status))
            jumlah[absensi.status] += 1
    return {"daftar": daftar, "jumlah": jumlah}


def rekap_per_divisi(daftar_absensi: list, kegiatan=None) -> dict:
    hasil = {}
    for absensi in daftar_absensi:
        if kegiatan is not None and absensi.kegiatan is not kegiatan:
            continue
        nama_divisi = absensi.anggota.divisi.nama_divisi
        if nama_divisi not in hasil:
            hasil[nama_divisi] = {status: 0 for status in Absensi.STATUS_VALID}
        hasil[nama_divisi][absensi.status] += 1
    return hasil