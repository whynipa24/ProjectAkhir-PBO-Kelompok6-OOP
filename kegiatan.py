from abc import ABC, abstractmethod
from datetime import date


class Kegiatan(ABC):
    def __init__(self, id_kegiatan: str, nama: str, tanggal: date, periode: str):
        if not id_kegiatan or not nama or not periode:
            raise ValueError("ID, nama, dan periode kegiatan tidak boleh kosong.")
        if not isinstance(tanggal, date):
            raise TypeError("Tanggal harus berupa objek date.")
        self._id_kegiatan = id_kegiatan
        self._nama = nama
        self._tanggal = tanggal
        self._periode = periode

    @property
    def id_kegiatan(self) -> str:
        return self._id_kegiatan

    @property
    def nama(self) -> str:
        return self._nama

    @property
    def tanggal(self) -> date:
        return self._tanggal

    @property
    def periode(self) -> str:
        return self._periode

    def ubah(self, nama: str, tanggal: date, periode: str) -> None:
        """Ubah data umum kegiatan. ID dan jenis kegiatan tidak berubah.

        Semua data diperiksa dulu; kalau ada yang salah, tidak ada yang diubah.
        """
        nama = (nama or "").strip()
        periode = (periode or "").strip()
        if not nama:
            raise ValueError("Nama kegiatan tidak boleh kosong.")
        if not periode:
            raise ValueError("Periode tidak boleh kosong.")
        if not isinstance(tanggal, date):
            raise TypeError("Tanggal harus berupa objek date.")
        self._nama = nama
        self._tanggal = tanggal
        self._periode = periode

    @abstractmethod
    def lihat_detail(self) -> str:
        """Setiap jenis kegiatan wajib menampilkan detailnya sendiri."""


class EventHima(Kegiatan):
    def __init__(self, id_kegiatan, nama, tanggal, periode, kategori_event: str):
        super().__init__(id_kegiatan, nama, tanggal, periode)
        if not kategori_event:
            raise ValueError("Kategori event tidak boleh kosong.")
        self._kategori_event = kategori_event

    @property
    def kategori_event(self) -> str:
        return self._kategori_event

    def ubah(self, nama, tanggal, periode, kategori_event=None) -> None:
        if kategori_event is not None:
            kategori_event = kategori_event.strip()
            if not kategori_event:
                raise ValueError("Kategori event tidak boleh kosong.")
        super().ubah(nama, tanggal, periode)
        if kategori_event is not None:
            self._kategori_event = kategori_event

    def lihat_detail(self) -> str:
        return (f"[Event HIMA] {self._nama} | {self._tanggal:%d-%m-%Y} | "
                f"Periode {self._periode} | Kategori: {self._kategori_event}")

    def kelola_event(self) -> str:
        return f"Event '{self._nama}' kategori {self._kategori_event} sedang dikelola panitia."


class RapatPleno(Kegiatan):
    def __init__(self, id_kegiatan, nama, tanggal, periode, urutan_pleno: int):
        super().__init__(id_kegiatan, nama, tanggal, periode)
        if not isinstance(urutan_pleno, int) or urutan_pleno < 1:
            raise ValueError("Urutan pleno harus bilangan bulat >= 1.")
        self._urutan_pleno = urutan_pleno

    @property
    def urutan_pleno(self) -> int:
        return self._urutan_pleno

    def ubah(self, nama, tanggal, periode, urutan_pleno=None) -> None:
        if urutan_pleno is not None and (
            not isinstance(urutan_pleno, int) or urutan_pleno < 1
        ):
            raise ValueError("Urutan pleno harus bilangan bulat >= 1.")
        super().ubah(nama, tanggal, periode)
        if urutan_pleno is not None:
            self._urutan_pleno = urutan_pleno

    def lihat_detail(self) -> str:
        return (f"[Rapat Pleno] {self._nama} | {self._tanggal:%d-%m-%Y} | "
                f"Periode {self._periode} | Pleno ke-{self._urutan_pleno}")

    def buat_rekap_pleno(self) -> str:
        return f"Rekap Pleno ke-{self._urutan_pleno}: '{self._nama}' ({self._tanggal:%d-%m-%Y})."
