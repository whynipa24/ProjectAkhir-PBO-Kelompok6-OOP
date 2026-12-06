import os

from flask import Flask

from sistem_hadir import SistemHadir


def create_app(sistem=None):
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-ganti-nanti")
    app.config["SISTEM"] = sistem if sistem is not None else SistemHadir()

    from web.routes import divisi_anggota
    app.register_blueprint(divisi_anggota.bp)

    return app


if __name__ == "__main__":
    create_app().run(debug=True)
