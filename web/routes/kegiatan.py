"""Route kegiatan (pemilik: Wishes).

Endpoint (untuk url_for): kegiatan.daftar_kegiatan, kegiatan.tambah_kegiatan,
kegiatan.detail_kegiatan, kegiatan.ubah_kegiatan, kegiatan.hapus_kegiatan

Disesuaikan dengan SistemHadir di branch main:
- SistemHadir menerima OBJEK (tambah_kegiatan(obj), hapus_kegiatan(obj)),
  jadi route membuat objek EventHima / RapatPleno dari form.
- cari_kegiatan(id) belum ada di SistemHadir, jadi dicari lewat daftar_kegiatan.
  Kalau Ariq menambahkannya nanti, route otomatis memakainya.
"""
from datetime import date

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
from kegiatan import EventHima, RapatPleno

kegiatan_bp = Blueprint("kegiatan", __name__)

# Kesalahan data bisa ValueError (data kosong/salah) atau TypeError (tanggal bukan date)
GALAT_DATA = (ValueError, TypeError)


def _sistem():
    return current_app.config["SISTEM"]


def _semua_kegiatan():
    daftar = _sistem().daftar_kegiatan      # property di main; method di kontrak
    return daftar() if callable(daftar) else daftar


def _cari(id_kegiatan):
    sistem = _sistem()
    if hasattr(sistem, "cari_kegiatan"):
        return sistem.cari_kegiatan(id_kegiatan)
    for k in _semua_kegiatan():
        if k.id_kegiatan == id_kegiatan:
            return k
    raise ValueError("Kegiatan tidak ditemukan.")


def _ke_tanggal(teks):
    """Ubah teks 'YYYY-MM-DD' dari <input type=date> menjadi objek date."""
    try:
        return date.fromisoformat((teks or "").strip())
    except ValueError:
        raise ValueError("Tanggal tidak valid. Pilih tanggal dari kalender.")


def _ke_urutan(teks):
    try:
        return int((teks or "").strip())
    except ValueError:
        raise ValueError("Urutan pleno harus bilangan bulat >= 1.")


def _simpan_perubahan(kegiatan):
    """Simpan objek yang sudah diubah ke penyimpanan (penting untuk SQLite)."""
    sistem = _sistem()
    if hasattr(sistem, "perbarui_kegiatan"):
        sistem.perbarui_kegiatan(kegiatan)
    else:
        # Sementara: SistemHadir belum punya method resmi untuk ini.
        # TODO: minta Ariq menambahkan SistemHadir.perbarui_kegiatan(kegiatan).
        sistem._repo.perbarui("kegiatan", kegiatan)


@kegiatan_bp.route("/kegiatan")
@login_required
def daftar_kegiatan():
    return render_template("kegiatan.html", daftar_kegiatan=_semua_kegiatan())


@kegiatan_bp.route("/kegiatan/tambah", methods=["GET", "POST"])
@admin_required
def tambah_kegiatan():
    isian = {}
    if request.method == "POST":
        isian = request.form.to_dict()
        try:
            jenis = isian.get("jenis", "")
            id_kegiatan = _sistem().buat_id_kegiatan()
            nama = isian.get("nama", "").strip()
            tanggal = _ke_tanggal(isian.get("tanggal"))
            periode = isian.get("periode", "").strip()
            if jenis == "EventHima":
                kegiatan = EventHima(id_kegiatan, nama, tanggal, periode,
                                     isian.get("kategori_event", "").strip())
            elif jenis == "RapatPleno":
                kegiatan = RapatPleno(id_kegiatan, nama, tanggal, periode,
                                      _ke_urutan(isian.get("urutan_pleno")))
            else:
                raise ValueError("Pilih jenis kegiatan terlebih dahulu.")
            _sistem().tambah_kegiatan(kegiatan)
            flash("Kegiatan berhasil ditambahkan.", "sukses")
            return redirect(url_for("kegiatan.daftar_kegiatan"))
        except GALAT_DATA as e:
            flash(str(e), "error")
    return render_template("kegiatan_form.html", kegiatan=None, isian=isian,
                           id_berikutnya=_sistem().buat_id_kegiatan())


@kegiatan_bp.route("/kegiatan/<id>")
@login_required
def detail_kegiatan(id):
    try:
        kegiatan = _cari(id)
    except ValueError as e:
        flash(str(e), "error")
        return redirect(url_for("kegiatan.daftar_kegiatan"))
    return render_template("kegiatan_detail.html", kegiatan=kegiatan,
                           detail=kegiatan.lihat_detail())


@kegiatan_bp.route("/kegiatan/<id>/ubah", methods=["GET", "POST"])
@admin_required
def ubah_kegiatan(id):
    try:
        kegiatan = _cari(id)
    except ValueError as e:
        flash(str(e), "error")
        return redirect(url_for("kegiatan.daftar_kegiatan"))
    if request.method == "POST":
        try:
            nama = request.form.get("nama", "")
            tanggal = _ke_tanggal(request.form.get("tanggal"))
            periode = request.form.get("periode", "")
            if isinstance(kegiatan, EventHima):
                kegiatan.ubah(nama, tanggal, periode,
                              kategori_event=request.form.get("kategori_event", ""))
            elif isinstance(kegiatan, RapatPleno):
                kegiatan.ubah(nama, tanggal, periode,
                              urutan_pleno=_ke_urutan(request.form.get("urutan_pleno")))
            else:
                kegiatan.ubah(nama, tanggal, periode)
            _simpan_perubahan(kegiatan)
            flash("Kegiatan berhasil diubah.", "sukses")
            return redirect(url_for("kegiatan.daftar_kegiatan"))
        except GALAT_DATA as e:
            flash(str(e), "error")
    return render_template("kegiatan_form.html", kegiatan=kegiatan, isian={})


@kegiatan_bp.route("/kegiatan/<id>/hapus", methods=["POST"])
@admin_required
def hapus_kegiatan(id):
    try:
        _sistem().hapus_kegiatan(_cari(id))
        flash("Kegiatan dan absensinya berhasil dihapus.", "sukses")
    except GALAT_DATA as e:
        flash(str(e), "error")
    return redirect(url_for("kegiatan.daftar_kegiatan"))
