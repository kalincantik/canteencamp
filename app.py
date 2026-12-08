"""Titik masuk aplikasi Canteen Camp (Flask).

Jalankan:  python app.py   ->  http://127.0.0.1:5000
Login contoh: admin / admin123   |   kasir / kasir123
"""
import os

from flask import Flask, jsonify, send_from_directory, session

from config.koneksi import KoneksiDB
from controller.api.auth_api import AuthApiController
from controller.api.master_api import KategoriApiController, PenggunaApiController, ProdukApiController
from controller.api.transaksi_api import LaporanApiController, StokApiController, TransaksiApiController
from controller.authController import AuthController
from controller.dashboardController import DashboardController
from controller.kategoriController import KategoriController
from controller.laporanController import LaporanController
from controller.penggunaController import PenggunaController
from controller.penjualanController import PenjualanController
from controller.produkController import ProdukController
from controller.stokController import StokController
from dao.userDAO import UserDAO
from util import format as fmt

MENU = {  # kunci -> (label, endpoint)
    "dashboard": ("Dashboard", "dashboard.index"),
    "penjualan": ("Transaksi Penjualan", "penjualan.index"),
    "riwayat":   ("Riwayat Transaksi", "riwayat.index"),
    "produk":    ("Manajemen Produk", "produk.index"),
    "kategori":  ("Manajemen Kategori", "kategori.index"),
    "stok":      ("Manajemen Stok", "stok.index"),
    "laporan":   ("Laporan Penjualan", "laporan.index"),
    "pengguna":  ("Manajemen Pengguna", "pengguna.index"),
}


FRONTEND_DIR = os.path.join(os.path.dirname(__file__), "frontend")


def buat_app() -> Flask:
    app = Flask(__name__)
    app.secret_key = os.environ.get("KANTIN_SECRET", "ganti-dengan-kunci-rahasia-sendiri")
    app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax")
    KoneksiDB()                                   # Singleton: buka koneksi + siapkan DB

    for ctrl in (AuthController, DashboardController, ProdukController, KategoriController,
                 StokController, PenggunaController, PenjualanController, LaporanController,
                 AuthApiController, KategoriApiController, ProdukApiController, PenggunaApiController,
                 StokApiController, TransaksiApiController, LaporanApiController):
        ctrl().register(app)

    # Frontend buatan sendiri: taruh file HTML/CSS/JS di folder frontend/ -> buka http://127.0.0.1:5000/ui/
    @app.get("/ui/", defaults={"berkas": "index.html"})
    @app.get("/ui/<path:berkas>")
    def ui(berkas):
        return send_from_directory(FRONTEND_DIR, berkas)

    @app.errorhandler(404)
    def tidak_ada(e):
        from flask import request
        if request.path.startswith("/api/"):
            return jsonify({"error": "Alamat API tidak ditemukan"}), 404
        return e

    app.jinja_env.filters.update(rupiah=fmt.rupiah, angka=fmt.angka, waktu=fmt.waktu)

    @app.context_processor
    def konteks():
        uid = session.get("id_user")
        user = UserDAO().cari_id(uid) if uid else None
        menu = [(k, *MENU[k]) for k in user.menu_diizinkan()] if user else []
        return {"pengguna": user, "menu": menu}

    return app


app = buat_app()

if __name__ == "__main__":
    app.run(debug=True)
