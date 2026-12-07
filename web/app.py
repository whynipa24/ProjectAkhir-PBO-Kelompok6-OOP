import os

from flask import Flask

from repositori_sqlite import RepositoriSQLite
from sistem_hadir import SistemHadir


def create_app(sistem=None):
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-ganti-nanti")
    if sistem is None:
        sistem = SistemHadir(RepositoriSQLite("si_hadir.db"))
    app.config["SISTEM"] = sistem

    from web.routes import auth, divisi_anggota
    app.register_blueprint(auth.bp)
    app.register_blueprint(divisi_anggota.bp)

    return app


if __name__ == "__main__":
    # threaded=False: koneksi SQLite hanya boleh dipakai di thread pembuatnya
    create_app().run(debug=True, threaded=False)