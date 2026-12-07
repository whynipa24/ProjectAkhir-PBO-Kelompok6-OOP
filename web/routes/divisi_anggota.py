from flask import (
    Blueprint,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)

from anggota import Anggota
from divisi import Divisi

bp = Blueprint("divisi_anggota", __name__)


def _sistem():
    return current_app.config["SISTEM"]


def _cari_divisi(id_divisi):
    for divisi in _sistem().daftar_divisi:
        if divisi.id_divisi == id_divisi:
            return divisi
    raise ValueError("Divisi tidak ditemukan.")


@bp.route("/divisi")
def daftar_divisi():
    return render_template("divisi.html", daftar_divisi=_sistem().daftar_divisi)


@bp.route("/divisi/tambah", methods=["POST"])
def tambah_divisi():
    id_divisi = request.form.get("id_divisi", "").strip()
    nama_divisi = request.form.get("nama_divisi", "").strip()
    try:
        _sistem().tambah_divisi(Divisi(id_divisi, nama_divisi))
        flash(f"Divisi '{nama_divisi}' berhasil ditambahkan.", "sukses")
    except ValueError as e:
        flash(str(e), "error")
    return redirect(url_for("divisi_anggota.daftar_divisi"))


@bp.route("/divisi/<id_divisi>/hapus", methods=["POST"])
def hapus_divisi(id_divisi):
    try:
        _sistem().hapus_divisi(_cari_divisi(id_divisi))
        flash("Divisi berhasil dihapus.", "sukses")
    except ValueError as e:
        flash(str(e), "error")
    return redirect(url_for("divisi_anggota.daftar_divisi"))
@bp.route("/anggota")
def daftar_anggota():
    return render_template(
        "anggota.html",
        daftar_anggota=_sistem().daftar_anggota,
        daftar_divisi=_sistem().daftar_divisi,
    )


@bp.route("/anggota/tambah", methods=["POST"])
def tambah_anggota():
    id_anggota = request.form.get("id_anggota", "").strip()
    nama = request.form.get("nama", "").strip()
    id_divisi = request.form.get("id_divisi", "").strip()
    try:
        divisi = _cari_divisi(id_divisi)
        _sistem().tambah_anggota(Anggota(id_anggota, nama, divisi))
        flash(f"Anggota '{nama}' berhasil ditambahkan.", "sukses")
    except ValueError as e:
        flash(str(e), "error")
    return redirect(url_for("divisi_anggota.daftar_anggota"))