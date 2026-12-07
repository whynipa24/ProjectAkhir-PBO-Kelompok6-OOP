
import os

from flask import (
    Flask,
    abort,
    redirect,
    render_template,
    session,
    url_for,
)

from repositori_sqlite import RepositoriSQLite
from sistem_hadir import SistemHadir


def create_app(sistem=None):
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-ganti-nanti")

    if sistem is None:
        sistem = SistemHadir(RepositoriSQLite("si_hadir.db"))

    app.config["SISTEM"] = sistem

    @app.context_processor
    def inject_pengguna():
        pengguna = next(
            (
                p for p in sistem.daftar_pengguna
                if p.id_pengguna == session.get("user_id")
            ),
            None,
        )
        return {"pengguna": pengguna}

    @app.route("/")
    def beranda():
        if session.get("user_id") is None:
            return redirect(url_for("auth.login"))

        pengguna = next(
            (
                p for p in sistem.daftar_pengguna
                if p.id_pengguna == session.get("user_id")
            ),
            None,
        )

        if pengguna is None:
            session.clear()
            return redirect(url_for("auth.login"))

        return render_template(
            "beranda.html",
            pengguna=pengguna,
            jumlah_divisi=len(sistem.daftar_divisi),
            jumlah_anggota=len(sistem.daftar_anggota),
            jumlah_kegiatan=len(sistem.daftar_kegiatan),
        )

    from web.routes import auth, divisi_anggota, kegiatan, absensi_rekap

    app.register_blueprint(auth.bp)
    app.register_blueprint(divisi_anggota.bp)
    app.register_blueprint(kegiatan.kegiatan_bp)
    app.register_blueprint(absensi_rekap.bp)

    return app


if __name__ == "__main__":
    create_app().run(debug=True, threaded=False)
