from datetime import date
from controller.base_controller import BaseController, SEMUA
from dao.produkDAO import ProdukDAO
from dao.transaksiDAO import TransaksiDAO


class DashboardController(BaseController):
    def __init__(self):
        super().__init__()
        self.produk_dao = ProdukDAO()
        self.trx_dao = TransaksiDAO()

    def daftar_route(self):
        return [("/dashboard", "dashboard.index", self.index, ["GET"], SEMUA)]

    def index(self):
        user = self.pengguna_sekarang()
        scope = user.lingkup_transaksi()
        hari = date.today().isoformat()
        return self.tampil(
            "dashboard.html",
            hari_ini=self.trx_dao.ringkasan(hari, hari, scope),
            total_produk=self.produk_dao.hitung(),
            jml_menipis=self.produk_dao.hitung_menipis(),
            terbaru=self.trx_dao.riwayat(scope, limit=5),
            menipis=self.produk_dao.stok_menipis(limit=5))
