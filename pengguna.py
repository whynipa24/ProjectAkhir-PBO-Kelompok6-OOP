
class Pengguna:
    PERAN = "pengguna"

    def __init__(
        self,
        id_pengguna: int | None,
        nama: str,
        username: str,
        password_hash: str
    ):
        if id_pengguna is not None:
            if not isinstance(id_pengguna, int) or isinstance(id_pengguna, bool):
                raise TypeError("ID pengguna harus berupa bilangan bulat.")
            if id_pengguna < 1:
                raise ValueError("ID pengguna harus lebih dari 0.")

        if not isinstance(nama, str):
            raise TypeError("Nama pengguna harus berupa teks.")
        if not isinstance(username, str):
            raise TypeError("Username harus berupa teks.")
        if not isinstance(password_hash, str):
            raise TypeError("Password hash harus berupa teks.")

        nama = nama.strip()
        username = username.strip()
        password_hash = password_hash.strip()

        if not nama:
            raise ValueError("Nama pengguna tidak boleh kosong.")
        if not username:
            raise ValueError("Username tidak boleh kosong.")
        if not password_hash:
            raise ValueError("Password hash tidak boleh kosong.")

        self._id_pengguna = id_pengguna
        self._nama = nama
        self._username = username
        self._password_hash = password_hash

    @property
    def id_pengguna(self) -> int | None:
        return self._id_pengguna

    @property
    def nama(self) -> str:
        return self._nama

    @property
    def username(self) -> str:
        return self._username

    @property
    def password_hash(self) -> str:
        return self._password_hash

    @property
    def peran(self) -> str:
        return self.PERAN

    def boleh_kelola(self) -> bool:
        return self.peran == "admin"

    def info(self) -> str:
        return f"{self._nama} ({self._username}) - {self.peran}"

class Pengurus(Pengguna):
    """Pengguna dengan hak akses sebagai Pengurus HIMA."""

    PERAN = "pengurus"

class Admin(Pengguna):
    """Pengguna dengan hak akses sebagai Admin."""

    PERAN = "admin"
