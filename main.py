"""SI-HADIR: Sistem Informasi Kehadiran HIMA (antarmuka konsol).

Menjalankan: python main.py
"""
from absensi import Absensi
from anggota import Anggota
from divisi import Divisi
from kegiatan import EventHima, RapatPleno
from sistem_hadir import SistemHadir


# ---------- Fungsi bantu input ----------
def minta_teks(pesan: str) -> str:
    """Minta teks tidak kosong; ulangi sampai valid."""
    while True:
        nilai = input(pesan).strip()
        if nilai:
            return nilai
        print("  [!] Isian tidak boleh kosong. Coba lagi.")


def pilih_dari_daftar(judul: str, daftar, tampil):
    """Tampilkan daftar bernomor, kembalikan item pilihan (None jika batal/kosong)."""
    daftar = list(daftar)
    if not daftar:
        print(f"  [!] Belum ada data {judul}. Tambahkan dulu lewat menu.")
        return None
    print(f"\nPilih {judul}:")
    for i, item in enumerate(daftar, start=1):
        print(f"  {i}. {tampil(item)}")
    print("  0. Batal")
    while True:
        pilihan = input("Nomor: ").strip()
        if pilihan == "0":
            return None
        if pilihan.isdigit() and 1 <= int(pilihan) <= len(daftar):
            return daftar[int(pilihan) - 1]
        print("  [!] Nomor tidak valid. Coba lagi.")


def cetak_rekap(data, indent: int = 2) -> None:
    """Cetak dict (boleh bersarang) hasil rekap."""
    spasi = " " * indent
    if isinstance(data, dict):
        for kunci, nilai in data.items():
            if isinstance(nilai, dict):
                print(f"{spasi}{kunci}:")
                cetak_rekap(nilai, indent + 4)
            else:
                print(f"{spasi}{kunci}: {nilai}")
    else:
        print(f"{spasi}{data}")


# ---------- Aksi menu ----------
def tambah_divisi(sistem: SistemHadir) -> None:
    id_divisi = minta_teks("ID divisi   : ")
    nama = minta_teks("Nama divisi : ")
    sistem.tambah_divisi(Divisi(id_divisi, nama))
    print("  Divisi berhasil ditambahkan.")


def tambah_anggota(sistem: SistemHadir) -> None:
    divisi = pilih_dari_daftar("divisi", sistem.daftar_divisi, lambda d: d.info())
    if divisi is None:
        return
    id_anggota = minta_teks("ID anggota   : ")
    nama = minta_teks("Nama anggota : ")
    anggota = Anggota(id_anggota, nama, divisi)
    sistem.tambah_anggota(anggota)
    divisi.tambah_anggota(anggota)
    print("  Anggota berhasil ditambahkan.")


def tambah_kegiatan(sistem: SistemHadir) -> None:
    print("\nJenis kegiatan:\n  1. Event HIMA\n  2. Rapat Pleno\n  0. Batal")
    jenis = input("Nomor: ").strip()
    if jenis not in ("1", "2"):
        if jenis != "0":
            print("  [!] Pilihan tidak valid.")
        return
    id_kegiatan = minta_teks("ID kegiatan : ")
    nama = minta_teks("Nama kegiatan: ")
    tanggal = minta_teks("Tanggal (mis. 2026-12-01): ")
    periode = minta_teks("Periode (mis. 2026/2027): ")
    if jenis == "1":
        kategori = minta_teks("Kategori event: ")
        kegiatan = EventHima(id_kegiatan, nama, tanggal, periode, kategori)
    else:
        urutan = minta_teks("Rapat pleno ke-: ")
        kegiatan = RapatPleno(id_kegiatan, nama, tanggal, periode, urutan)
    sistem.tambah_kegiatan(kegiatan)
    print("  Kegiatan berhasil ditambahkan.")


def catat_absensi(sistem: SistemHadir) -> None:
    kegiatan = pilih_dari_daftar("kegiatan", sistem.daftar_kegiatan, lambda k: k.nama)
    if kegiatan is None:
        return
    anggota = pilih_dari_daftar("anggota", sistem.daftar_anggota, lambda a: a.info())
    if anggota is None:
        return
    status = pilih_dari_daftar("status", Absensi.STATUS_VALID, str)
    if status is None:
        return
    absensi = sistem.catat_absensi(kegiatan, anggota, status)
    print("  Tersimpan:", absensi.info() if absensi else f"{anggota.nama} - {status}")


def lihat_daftar(sistem: SistemHadir) -> None:
    print("\n=== Divisi ===")
    for d in sistem.daftar_divisi:
        print(" ", d.info())
    print("\n=== Anggota ===")
    for a in sistem.daftar_anggota:
        print(" ", a.info())
    print("\n=== Kegiatan ===")
    for k in sistem.daftar_kegiatan:
        print(" ", k.nama)


def detail_kegiatan(sistem: SistemHadir) -> None:
    kegiatan = pilih_dari_daftar("kegiatan", sistem.daftar_kegiatan, lambda k: k.nama)
    if kegiatan is not None:
        print("\n" + str(kegiatan.lihat_detail()))  # polimorfisme


def rekap_kegiatan(sistem: SistemHadir) -> None:
    kegiatan = pilih_dari_daftar("kegiatan", sistem.daftar_kegiatan, lambda k: k.nama)
    if kegiatan is not None:
        print(f"\nRekap absensi '{kegiatan.nama}':")
        cetak_rekap(sistem.rekap_absensi(kegiatan))


def rekap_divisi(sistem: SistemHadir) -> None:
    kegiatan = pilih_dari_daftar("kegiatan", sistem.daftar_kegiatan, lambda k: k.nama)
    if kegiatan is not None:
        print(f"\nRekap per divisi untuk '{kegiatan.nama}':")
        cetak_rekap(sistem.rekap_per_divisi(kegiatan))


MENU = {
    "1": ("Tambah divisi", tambah_divisi),
    "2": ("Tambah anggota", tambah_anggota),
    "3": ("Tambah kegiatan", tambah_kegiatan),
    "4": ("Catat / ubah absensi", catat_absensi),
    "5": ("Lihat daftar data", lihat_daftar),
    "6": ("Detail kegiatan", detail_kegiatan),
    "7": ("Rekap absensi per kegiatan", rekap_kegiatan),
    "8": ("Rekap absensi per divisi", rekap_divisi),
}


def main() -> None:
    sistem = SistemHadir()
    while True:
        print("\n===== SI-HADIR (HIMA Sistem Informasi) =====")
        for no, (label, _) in MENU.items():
            print(f"  {no}. {label}")
        print("  0. Keluar")
        pilihan = input("Pilih menu: ").strip()
        if pilihan == "0":
            print("Terima kasih. Sampai jumpa!")
            break
        if pilihan not in MENU:
            print("  [!] Menu tidak tersedia.")
            continue
        try:
            MENU[pilihan][1](sistem)
        except ValueError as galat:
            # Masukan tidak valid ditolak, program tetap berjalan
            print(f"  [!] Gagal: {galat}")


if __name__ == "__main__":
    main()