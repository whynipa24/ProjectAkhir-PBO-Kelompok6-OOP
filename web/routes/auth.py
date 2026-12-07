from flask import (
    Blueprint,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

from auth import verify_password

bp = Blueprint("auth", __name__)

def _sistem():
    return current_app.config["SISTEM"]

@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("login.html")

    username = request.form.get("username", "").strip()
    password = request.form.get("password", "")

    if not username or not password:
        flash("Username dan password harus diisi.", "error")
        return render_template("login.html")

    pengguna = _sistem().cari_pengguna_username(username)

    if pengguna is None or not verify_password(
        pengguna.password_hash, password
    ):
        flash("Username atau password salah.", "error")
        return render_template("login.html")

    session.clear()
    session["user_id"] = pengguna.id_pengguna
    session["peran"] = pengguna.peran
    session["nama"] = pengguna.nama

    flash(f"Selamat datang, {pengguna.nama}!", "sukses")
    return redirect(url_for("divisi_anggota.daftar_divisi"))

@bp.route("/logout", methods=["POST"])
def logout():
    session.clear()
    flash("Kamu berhasil logout.", "sukses")
    return redirect(url_for("auth.login"))
