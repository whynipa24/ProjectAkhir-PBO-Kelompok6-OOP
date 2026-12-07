import os

from flask import Flask, redirect, render_template, session, url_for

from auth import login_required
from repositori_sqlite import RepositoriSQLite
from sistem_hadir import SistemHadir


def create_app(sistem=None):
    app = Flask(__name__)
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-ganti-nanti')
    if sistem is None:
        sistem = SistemHadir(RepositoriSQLite('si_hadir.db'))
    app.config['SISTEM'] = sistem

    from web.routes import absensi_rekap, auth, divisi_anggota, kegiatan
    app.register_blueprint(auth.bp)
    app.register_blueprint(divisi_anggota.bp)
    app.register_blueprint(kegiatan.kegiatan_bp)
    app.register_blueprint(absensi_rekap.bp)

    def pengguna_aktif():
        return next((p for p in sistem.daftar_pengguna
                     if p.id_pengguna == session.get('user_id')), None) if session.get('user_id') is not None else None

    @app.context_processor
    def konteks_pengguna():
        return {'pengguna': pengguna_aktif()}

    @app.route('/')
    @login_required
    def beranda():
        if pengguna_aktif() is None:
            session.clear()
            return redirect(url_for('auth.login'))
        return render_template('beranda.html', jumlah_divisi=len(sistem.daftar_divisi),
                               jumlah_anggota=len(sistem.daftar_anggota),
                               jumlah_kegiatan=len(sistem.daftar_kegiatan))

    @app.before_request
    def validasi_sesi():
        if session.get('user_id') is not None and pengguna_aktif() is None:
            session.clear()

    return app


if __name__ == '__main__':
    create_app().run(debug=True, threaded=False)
