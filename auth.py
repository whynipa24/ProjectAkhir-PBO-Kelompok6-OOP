from werkzeug.security import (
    generate_password_hash,
    check_password_hash,
)


def hash_password(password: str) -> str:
   
    if not isinstance(password, str):
        raise TypeError("Password harus berupa teks.")

    if not password:
        raise ValueError("Password tidak boleh kosong.")

    return generate_password_hash(password)


def verify_password(password_hash: str, password: str) -> bool:

    if not isinstance(password_hash, str):
        return False

    if not isinstance(password, str):
        return False

    if not password_hash or not password:
        return False

    try:
        return check_password_hash(password_hash, password)
    except (ValueError, TypeError):
        return False
