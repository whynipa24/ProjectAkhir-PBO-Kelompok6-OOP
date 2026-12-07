from flask import (
    Blueprint,
    abort,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

from absensi import Absensi
from auth import admin_required, login_required

bp = Blueprint('absensi_rekap', __name__)


def _sistem():
    return current_app.config['SISTEM']


def _cari(koleksi, atribut, id_objek):
    for objek in koleksi:
        if getattr(objek, atribut) == id_objek:
            return objek
    raise ValueError('Data tidak ditemukan.')


@bp.route('/absensi', methods=['GET', 'POST'])
@login_required
def absensi():
    sistem = _sistem()
    if request.method == 'POST':
        if session.get('peran') != 'admin':
            abort(403)
        try:
            kegiatan = _cari(sistem.daftar_kegiatan, 'id_kegiatan', request.form.get('id_kegiatan'))
            anggota = _cari(sistem.daftar_anggota, 'id_anggota', request.form.get('id_anggota'))
            sistem.catat_absensi(kegiatan, anggota, request.form.get('status', ''))
            flash('Absensi berhasil disimpan.', 'sukses')
        except (ValueError, TypeError) as e:
            flash(str(e), 'error')
        return redirect(url_for('absensi_rekap.absensi'))
    return render_template('absensi.html', daftar_kegiatan=sistem.daftar_kegiatan,
                           daftar_anggota=sistem.daftar_anggota, daftar_absensi=sistem.daftar_absensi,
                           status_valid=Absensi.STATUS_VALID)


@bp.route('/absensi/<id_kegiatan>/<id_anggota>/hapus', methods=['POST'])
@admin_required
def hapus_absensi(id_kegiatan, id_anggota):
    sistem = _sistem()
    try:
        kegiatan = _cari(sistem.daftar_kegiatan, 'id_kegiatan', id_kegiatan)
        anggota = _cari(sistem.daftar_anggota, 'id_anggota', id_anggota)
        sistem.hapus_absensi(kegiatan, anggota)
        flash('Absensi berhasil dihapus.', 'sukses')
    except (ValueError, TypeError) as e:
        flash(str(e), 'error')
    return redirect(url_for('absensi_rekap.absensi'))


@bp.route('/rekap/divisi')
@login_required
def rekap_divisi():
    return render_template('rekap_divisi.html', rekap=_sistem().rekap_per_divisi())


@bp.route('/rekap/kegiatan/<id>')
@login_required
def rekap_kegiatan(id):
    sistem = _sistem()
    try:
        kegiatan = _cari(sistem.daftar_kegiatan, 'id_kegiatan', id)
        return render_template('rekap_kegiatan.html', kegiatan=kegiatan, rekap=sistem.rekap_absensi(kegiatan))
    except ValueError as e:
        flash(str(e), 'error')
        return redirect(url_for('kegiatan.daftar_kegiatan'))
