from datetime import date
from flask import session
from controller.api.base_api import BaseApiController, ApiError
from controller.base_controller import PUBLIK, SEMUA
from dao.produkDAO import ProdukDAO
from dao.transaksiDAO import TransaksiDAO
from util.serializer import user_dict, transaksi_dict, produk_dict


class AuthApiController(BaseApiController):
    def __init__(self):
        super().__init__()
        self.produk_dao, self.trx_dao = ProdukDAO(), TransaksiDAO()

    def daftar_route(self):
        return [
            ("/api/login", "api.login", self.login, ["POST"], PUBLIK),
            ("/api/logout", "api.logout", self.logout, ["POST"], PUBLIK),
            ("/api/me", "api.me", self.me, ["GET"], SEMUA),
            ("/api/dashboard", "api.dashboard", self.dashboard, ["GET"], SEMUA),
        ]

    def login(self):
        d = self.body()
        user = self._user_dao.login(str(d.get("username", "")), str(d.get("password", "")))
        if user is None:
            raise ApiError("Username/password salah atau akun nonaktif", 401)
        session.clear()
        session["id_user"] = user.id_user
        return user_dict(user, dengan_menu=True)

    def logout(self):
        session.clear()
        return {"ok": True}

    def me(self):
        return user_dict(self.pengguna_sekarang(), dengan_menu=True)

    def dashboard(self):
        user = self.pengguna_sekarang()
        scope = user.lingkup_transaksi()
        hari = date.today().isoformat()
        return {"hari_ini": self.trx_dao.ringkasan(hari, hari, scope),
                "total_produk": self.produk_dao.hitung(),
                "jumlah_stok_menipis": self.produk_dao.hitung_menipis(),
                "transaksi_terbaru": [transaksi_dict(t) for t in self.trx_dao.riwayat(scope, limit=5)],
                "stok_menipis": [produk_dict(p) for p in self.produk_dao.stok_menipis(limit=5)]}
