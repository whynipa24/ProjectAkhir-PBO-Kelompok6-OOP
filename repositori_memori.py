from repositori import Repositori


class RepositoriMemori(Repositori):
    """Menyimpan data di memori (list), hilang saat program ditutup."""

    def __init__(self):
        self._data = {nama: [] for nama in self.KOLEKSI_VALID}

    def semua(self, koleksi: str) -> list:
        self.cek_koleksi(koleksi)
        return list(self._data[koleksi])

    def tambah(self, koleksi: str, objek) -> None:
        self.cek_koleksi(koleksi)
        self._data[koleksi].append(objek)

    def hapus(self, koleksi: str, objek) -> None:
        self.cek_koleksi(koleksi)
        lama = self._data[koleksi]
        sisa = [o for o in lama if o is not objek]
        if len(sisa) == len(lama):
            raise ValueError("Data tidak ditemukan.")
        self._data[koleksi] = sisa
