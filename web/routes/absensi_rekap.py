
from flask import (
    Blueprint,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)

from auth import admin_required, login_required
from absensi import Absensi


bp = Blueprint("absensi_rekap", __name__)


def _sistem():
    return current_app.config["SISTEM"]


def _cari_kegiatan(id_kegiatan):
    for kegiatan in _sistem().daftar_kegiatan:
        if kegiatan.id_kegiatan == id_kegiatan:
            return kegiatan
    raise ValueError("Kegiatan tidak ditemukan.")


def _cari_anggota(id_anggota):
    for anggota in _sistem().daftar_anggota:
        if anggota.id_anggota == id_anggota:
            return anggota
    raise ValueError("Anggota tidak ditemukan.")


@bp.route("/absensi", methods=["GET", "POST"])
@login_required
def absensi():
    sistem = _sistem()

    if request.method == "POST":
        try:
            kegiatan = _cari_kegiatan(request.form.get("id_kegiatan"))
            anggota = _cari_anggota(request.form.get("id_anggota"))
            status = request.form.get("status", "")

            sistem.catat_absensi(kegiatan, anggota, status)
            flash("Absensi berhasil disimpan.")
            return redirect(url_for("absensi_rekap.absensi"))

        except ValueError as e:
            flash(str(e))

    return render_template(
        "absensi.html",
        daftar_kegiatan=sistem.daftar_kegiatan,
        daftar_anggota=sistem.daftar_anggota,
        daftar_absensi=sistem.daftar_absensi,
        status_valid=Absensi.STATUS_VALID,
    )


@bp.route("/absensi/<id_kegiatan>/<id_anggota>/hapus", methods=["POST"])
@admin_required
def hapus_absensi(id_kegiatan, id_anggota):
    try:
        kegiatan = _cari_kegiatan(id_kegiatan)
        anggota = _cari_anggota(id_anggota)
        _sistem().hapus_absensi(kegiatan, anggota)
        flash("Absensi berhasil dihapus.")
    except ValueError as e:
        flash(str(e))

    return redirect(url_for("absensi_rekap.absensi"))


@bp.route("/rekap/divisi")
@login_required
def rekap_divisi():
    rekap = _sistem().rekap_per_divisi()
    return render_template("rekap_divisi.html", rekap=rekap)


@bp.route("/kegiatan/<id_kegiatan>/rekap")
@login_required
def rekap_kegiatan(id_kegiatan):
    try:
        kegiatan = _cari_kegiatan(id_kegiatan)
        rekap = _sistem().rekap_absensi(kegiatan)
    except ValueError as e:
        flash(str(e))
        return redirect(url_for("kegiatan.daftar_kegiatan"))

    return render_template(
        "rekap_kegiatan.html",
        kegiatan=kegiatan,
        rekap=rekap,
    )
