from datetime import datetime

from absensi import Absensi
from anggota import Anggota
from divisi import Divisi
from kegiatan import EventHima, RapatPleno
from sistem_hadir import SistemHadir

STATUS_PILIHAN = list(Absensi.STATUS_VALID)

MENU = """
=== SI-HADIR: Pencatatan Kehadiran HIMA ===
1. Tambah divisi
2. Tambah anggota
3. Tambah kegiatan
4. Catat absensi
5. Lihat daftar (divisi / anggota / kegiatan)
6. Detail kegiatan
7. Rekap absensi per kegiatan
8. Rekap per divisi
0. Keluar
"""


def input_teks(pesan):
    while True:
        nilai = input(pesan).strip()
        if nilai:
            return nilai
        print("  [!] Input tidak boleh kosong.")


def input_tanggal(pesan):
    while True:
        teks = input(pesan).strip()
        try:
            return datetime.strptime(teks, "%d-%m-%Y").date()
        except ValueError:
            print("  [!] Format tanggal harus dd-mm-yyyy, contoh 17-08-2026.")


def input_bilangan(pesan, minimum=1):
    while True:
        teks = input(pesan).strip()
        if teks.isdigit() and int(teks) >= minimum:
            return int(teks)
        print(f"  [!] Masukkan bilangan bulat >= {minimum}.")


def pilih_dari_daftar(judul, daftar, tampil):
    if not daftar:
        print(f"  [!] Belum ada data {judul}.")
        return None
    for i, item in enumerate(daftar, start=1):
        print(f"  {i}. {tampil(item)}")
    while True:
        teks = input(f"Pilih {judul} (nomor): ").strip()
        if teks.isdigit() and 1 <= int(teks) <= len(daftar):
            return daftar[int(teks) - 1]
        print("  [!] Nomor tidak valid, coba lagi.")


def tampil_kegiatan(k):
    return k.lihat_detail()


def tampil_info(obj):
    return obj.info()


def ringkas_jumlah(jumlah):
    return ", ".join(f"{status}={n}" for status, n in jumlah.items())


def tambah_divisi(sistem):
    id_divisi = sistem.buat_id_divisi()
    print(f"ID divisi    : {id_divisi} (otomatis)")
    nama = input_teks("Nama divisi : ")
    sistem.tambah_divisi(Divisi(id_divisi, nama))
    print("  Divisi berhasil ditambahkan.")


def tambah_anggota(sistem):
    divisi = pilih_dari_daftar("divisi", sistem.daftar_divisi, tampil_info)
    if divisi is None:
        return
    id_anggota = sistem.buat_id_anggota()
    print(f"ID anggota   : {id_anggota} (otomatis)")
    nama = input_teks("Nama anggota : ")
    sistem.tambah_anggota(Anggota(id_anggota, nama, divisi))
    print("  Anggota berhasil ditambahkan.")


def tambah_kegiatan(sistem):
    print("Jenis kegiatan: 1. Event HIMA  2. Rapat Pleno")
    jenis = input_teks("Pilih jenis (1/2): ")
    if jenis not in ("1", "2"):
        print("  [!] Jenis tidak valid.")
        return
    id_kegiatan = sistem.buat_id_kegiatan()
    print(f"ID kegiatan  : {id_kegiatan} (otomatis)")
    nama = input_teks("Nama kegiatan: ")
    tanggal = input_tanggal("Tanggal (dd-mm-yyyy): ")
    periode = input_teks("Periode      : ")
    if jenis == "1":
        kategori = input_teks("Kategori event: ")
        kegiatan = EventHima(id_kegiatan, nama, tanggal, periode, kategori)
    else:
        urutan = input_bilangan("Pleno ke-     : ")
        kegiatan = RapatPleno(id_kegiatan, nama, tanggal, periode, urutan)
    sistem.tambah_kegiatan(kegiatan)
    print("  Kegiatan berhasil ditambahkan.")


def catat_absensi(sistem):
    kegiatan = pilih_dari_daftar("kegiatan", sistem.daftar_kegiatan, tampil_kegiatan)
    if kegiatan is None:
        return
    anggota = pilih_dari_daftar("anggota", sistem.daftar_anggota, tampil_info)
    if anggota is None:
        return
    status = pilih_dari_daftar("status", STATUS_PILIHAN, str)
    sistem.catat_absensi(kegiatan, anggota, status)
    print("  Absensi berhasil dicatat.")


def lihat_daftar(sistem):
    print("Daftar: 1. Divisi  2. Anggota  3. Kegiatan")
    pilihan = input_teks("Pilih (1/2/3): ")
    peta = {
        "1": (sistem.daftar_divisi, tampil_info),
        "2": (sistem.daftar_anggota, tampil_info),
        "3": (sistem.daftar_kegiatan, tampil_kegiatan),
    }
    if pilihan not in peta:
        print("  [!] Pilihan tidak valid.")
        return
    daftar, tampil = peta[pilihan]
    if not daftar:
        print("  (kosong)")
    for i, item in enumerate(daftar, start=1):
        print(f"  {i}. {tampil(item)}")


def detail_kegiatan(sistem):
    kegiatan = pilih_dari_daftar("kegiatan", sistem.daftar_kegiatan, tampil_kegiatan)
    if kegiatan:
        print(kegiatan.lihat_detail())


def rekap_kegiatan(sistem):
    kegiatan = pilih_dari_daftar("kegiatan", sistem.daftar_kegiatan, tampil_kegiatan)
    if kegiatan is None:
        return
    hasil = sistem.rekap_absensi(kegiatan)
    print(f"\nRekap: {kegiatan.nama}")
    if not hasil["daftar"]:
        print("  (belum ada absensi)")
    for nama, status in hasil["daftar"]:
        print(f"  - {nama}: {status}")
    print(f"  Jumlah -> {ringkas_jumlah(hasil['jumlah'])}")


def rekap_divisi(sistem):
    print("Rekap per divisi: 1. Semua kegiatan  2. Satu kegiatan")
    pilihan = input_teks("Pilih (1/2): ")
    if pilihan == "1":
        kegiatan = None
    elif pilihan == "2":
        kegiatan = pilih_dari_daftar("kegiatan", sistem.daftar_kegiatan, tampil_kegiatan)
        if kegiatan is None:
            return
    else:
        print("  [!] Pilihan tidak valid.")
        return
    hasil = sistem.rekap_per_divisi(kegiatan)
    print("\nRekap per divisi:")
    if not hasil:
        print("  (belum ada absensi)")
    for nama_divisi, jumlah in hasil.items():
        print(f"  {nama_divisi}: {ringkas_jumlah(jumlah)}")


AKSI = {
    "1": tambah_divisi,
    "2": tambah_anggota,
    "3": tambah_kegiatan,
    "4": catat_absensi,
    "5": lihat_daftar,
    "6": detail_kegiatan,
    "7": rekap_kegiatan,
    "8": rekap_divisi,
}


def main():
    sistem = SistemHadir()
    while True:
        print(MENU)
        pilihan = input("Pilih menu: ").strip()
        if pilihan == "0":
            print("Terima kasih. Program selesai.")
            break
        aksi = AKSI.get(pilihan)
        if aksi is None:
            print("  [!] Menu tidak valid.")
            continue
        try:
            aksi(sistem)
        except ValueError as err:
            print(f"  [!] Kesalahan: {err}")


if __name__ == "__main__":
    main()