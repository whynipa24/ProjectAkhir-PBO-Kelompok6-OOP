from functools import wraps

from flask import abort, redirect, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash


def login_required(view_func):
    @wraps(view_func)
    def wrapped_view(*args, **kwargs):
        if session.get("user_id") is None:
            return redirect(url_for("auth.login"))

        return view_func(*args, **kwargs)

    return wrapped_view


def admin_required(view_func):
    @wraps(view_func)
    def wrapped_view(*args, **kwargs):
        if session.get("user_id") is None:
            return redirect(url_for("auth.login"))

        if session.get("peran") != "admin":
            abort(403)

        return view_func(*args, **kwargs)

    return wrapped_view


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



def masuk(sistem, username: str, password: str):

    if not isinstance(username, str) or not isinstance(password, str):
        raise TypeError("Username dan password harus berupa teks.")

    username = username.strip()
    pengguna = sistem.cari_pengguna_username(username)

    if pengguna is None or not verify_password(
        pengguna.password_hash, password
    ):
        raise ValueError("Username atau password salah.")

    return pengguna
