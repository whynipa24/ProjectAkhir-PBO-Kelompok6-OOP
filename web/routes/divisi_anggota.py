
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


def _cari_anggota(id_anggota):
    for anggota in _sistem().daftar_anggota:
        if anggota.id_anggota == id_anggota:
            return anggota
    raise ValueError("Anggota tidak ditemukan.")


# =========================
# ROUTE DIVISI
# =========================

@bp.route("/divisi")
def daftar_divisi():
    return render_template(
        "divisi.html",
        daftar_divisi=_sistem().daftar_divisi,
    )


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


@bp.route("/divisi/<id_divisi>/ubah", methods=["POST"])
def ubah_divisi(id_divisi):
    nama_baru = request.form.get("nama_divisi", "").strip()

    try:
        divisi = _cari_divisi(id_divisi)
        _sistem().ubah_divisi(divisi, nama_baru)
        flash("Nama divisi berhasil diubah.", "sukses")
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


# =========================
# ROUTE ANGGOTA
# =========================

@bp.route("/anggota")
def daftar_anggota():
    return render_template(
        "anggota.html",
        daftar_anggota=_sistem().daftar_anggota,
        daftar_divisi=_sistem().daftar_divisi,
    )


@bp.route("/anggota/tambah", methods=["GET", "POST"])
def tambah_anggota():
    sistem = _sistem()

    if request.method == "GET":
        return render_template(
            "anggota_form.html",
            anggota=None,
            daftar_divisi=sistem.daftar_divisi,
        )

    id_anggota = request.form.get("id_anggota", "").strip()
    nama = request.form.get("nama", "").strip()
    id_divisi = request.form.get("id_divisi", "").strip()

    try:
        divisi = _cari_divisi(id_divisi)
        sistem.tambah_anggota(Anggota(id_anggota, nama, divisi))
        flash(f"Anggota '{nama}' berhasil ditambahkan.", "sukses")
    except ValueError as e:
        flash(str(e), "error")

    return redirect(url_for("divisi_anggota.daftar_anggota"))


@bp.route("/anggota/<id>/ubah", methods=["GET", "POST"])
def ubah_anggota(id):
    sistem = _sistem()

    try:
        anggota = _cari_anggota(id)

        if request.method == "GET":
            return render_template(
                "anggota_form.html",
                anggota=anggota,
                daftar_divisi=sistem.daftar_divisi,
            )

        nama_baru = request.form.get("nama", "").strip()
        id_divisi = request.form.get("id_divisi", "").strip()
        divisi_baru = _cari_divisi(id_divisi)

        sistem.ubah_anggota(anggota, nama_baru, divisi_baru)
        flash("Data anggota berhasil diubah.", "sukses")

    except ValueError as e:
        flash(str(e), "error")

    return redirect(url_for("divisi_anggota.daftar_anggota"))


@bp.route("/anggota/<id>/hapus", methods=["POST"])
def hapus_anggota(id):
    try:
        anggota = _cari_anggota(id)
        _sistem().hapus_anggota(anggota)
        flash("Anggota berhasil dihapus.", "sukses")
    except ValueError as e:
        flash(str(e), "error")

    return redirect(url_for("divisi_anggota.daftar_anggota"))
