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
from auth import admin_required, login_required
from divisi import Divisi

bp = Blueprint('divisi_anggota', __name__)


def _sistem():
    return current_app.config['SISTEM']


def _cari_divisi(id_divisi):
    for divisi in _sistem().daftar_divisi:
        if divisi.id_divisi == id_divisi:
            return divisi
    raise ValueError('Divisi tidak ditemukan.')


def _cari_anggota(id_anggota):
    for anggota in _sistem().daftar_anggota:
        if anggota.id_anggota == id_anggota:
            return anggota
    raise ValueError('Anggota tidak ditemukan.')


@bp.route('/divisi')
@login_required
def daftar_divisi():
    return render_template('divisi.html', daftar_divisi=_sistem().daftar_divisi)


@bp.route('/divisi/tambah', methods=['GET', 'POST'])
@admin_required
def tambah_divisi():
    if request.method == 'POST':
        try:
            nama = request.form.get('nama', request.form.get('nama_divisi', '')).strip()
            _sistem().tambah_divisi(Divisi(_sistem().buat_id_divisi(), nama))
            flash('Divisi berhasil ditambahkan.', 'sukses')
            return redirect(url_for('divisi_anggota.daftar_divisi'))
        except (ValueError, TypeError) as e:
            flash(str(e), 'error')
    return render_template('divisi_form.html', divisi=None, id_berikutnya=_sistem().buat_id_divisi())


@bp.route('/divisi/<id>/ubah', methods=['GET', 'POST'])
@admin_required
def ubah_divisi(id):
    try:
        divisi = _cari_divisi(id)
        if request.method == 'POST':
            _sistem().ubah_divisi(
                divisi,
                request.form.get('nama_divisi', request.form.get('nama', '')).strip()
            )
            flash('Divisi berhasil diubah.', 'sukses')
            return redirect(url_for('divisi_anggota.daftar_divisi'))
        return render_template('divisi_form.html', divisi=divisi)
    except (ValueError, TypeError) as e:
        flash(str(e), 'error')
        return redirect(url_for('divisi_anggota.daftar_divisi'))


@bp.route('/divisi/<id>/hapus', methods=['POST'])
@admin_required
def hapus_divisi(id):
    try:
        _sistem().hapus_divisi(_cari_divisi(id))
        flash('Divisi berhasil dihapus.', 'sukses')
    except (ValueError, TypeError) as e:
        flash(str(e), 'error')
    return redirect(url_for('divisi_anggota.daftar_divisi'))


@bp.route('/anggota')
@login_required
def daftar_anggota():
    return render_template('anggota.html', daftar_anggota=_sistem().daftar_anggota, daftar_divisi=_sistem().daftar_divisi)


@bp.route('/anggota/tambah', methods=['GET', 'POST'])
@admin_required
def tambah_anggota():
    if request.method == 'POST':
        try:
            divisi = _cari_divisi(request.form.get('id_divisi', '').strip())
            _sistem().tambah_anggota(Anggota(_sistem().buat_id_anggota(), request.form.get('nama', '').strip(), divisi))
            flash('Anggota berhasil ditambahkan.', 'sukses')
            return redirect(url_for('divisi_anggota.daftar_anggota'))
        except (ValueError, TypeError) as e:
            flash(str(e), 'error')
    return render_template('anggota_form.html', anggota=None, daftar_divisi=_sistem().daftar_divisi,
                           id_berikutnya=_sistem().buat_id_anggota())


@bp.route('/anggota/<id>/ubah', methods=['GET', 'POST'])
@admin_required
def ubah_anggota(id):
    try:
        anggota = _cari_anggota(id)
        if request.method == 'POST':
            divisi = _cari_divisi(request.form.get('id_divisi', '').strip())
            _sistem().ubah_anggota(anggota, request.form.get('nama', '').strip(), divisi)
            flash('Anggota berhasil diubah.', 'sukses')
            return redirect(url_for('divisi_anggota.daftar_anggota'))
        return render_template('anggota_form.html', anggota=anggota, daftar_divisi=_sistem().daftar_divisi)
    except (ValueError, TypeError) as e:
        flash(str(e), 'error')
        return redirect(url_for('divisi_anggota.daftar_anggota'))


@bp.route('/anggota/<id>/hapus', methods=['POST'])
@admin_required
def hapus_anggota(id):
    try:
        _sistem().hapus_anggota(_cari_anggota(id))
        flash('Anggota berhasil dihapus.', 'sukses')
    except (ValueError, TypeError) as e:
        flash(str(e), 'error')
    return redirect(url_for('divisi_anggota.daftar_anggota'))
