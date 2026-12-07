from abc import ABC, abstractmethod


class Repositori(ABC):
    """Aturan dasar 'gudang arsip' untuk SistemHadir."""

    KOLEKSI_VALID = ("kegiatan", "divisi", "anggota", "absensi", "pengguna")

    @classmethod
    def cek_koleksi(cls, koleksi: str) -> None:
        if koleksi not in cls.KOLEKSI_VALID:
            raise ValueError(
                f"Koleksi '{koleksi}' tidak dikenal. "
                f"Pilihan: {', '.join(cls.KOLEKSI_VALID)}."
            )

    @abstractmethod
    def semua(self, koleksi: str) -> list:
        """Kembalikan SALINAN daftar isi koleksi."""

    @abstractmethod
    def tambah(self, koleksi: str, objek) -> None:
        """Simpan satu objek ke koleksi."""

    @abstractmethod
    def hapus(self, koleksi: str, objek) -> None:
        """Hapus satu objek dari koleksi. ValueError kalau tidak ada."""

    def perbarui(self, koleksi: str, objek) -> None:
        """Simpan perubahan pada objek yang sudah ada. Bawaan: tidak melakukan apa-apa
        (cukup untuk penyimpanan memori, karena objeknya sendiri yang berubah)."""
        self.cek_koleksi(koleksi)
