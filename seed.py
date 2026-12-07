from auth import hash_password
from pengguna import Admin


def seed_admin(
    sistem,
    id_pengguna: int,
    nama: str,
    username: str,
    password: str,
) -> Admin:

    if not isinstance(username, str):
        raise TypeError("Username harus berupa teks.")

    username = username.strip()

    if not username:
        raise ValueError("Username tidak boleh kosong.")

    pengguna_ada = sistem.cari_pengguna_username(username)

    if pengguna_ada is not None:
        if pengguna_ada.peran == "admin":
            return pengguna_ada

        raise ValueError("Username sudah digunakan oleh pengguna lain.")

    admin = Admin(
        id_pengguna=id_pengguna,
        nama=nama,
        username=username,
        password_hash=hash_password(password),
    )

    sistem.tambah_pengguna(admin)
    return admin
