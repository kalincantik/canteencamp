from datetime import date
from flask import request
from controller.base_controller import BaseController, ADMIN
from dao.transaksiDAO import TransaksiDAO


class LaporanController(BaseController):
    def __init__(self):
        super().__init__()
        self.trx_dao = TransaksiDAO()

    def daftar_route(self):
        return [("/laporan", "laporan.index", self.index, ["GET"], ADMIN)]

    def index(self):
        hari = date.today().replace(day=1).isoformat()
        dari = request.args.get("dari") or hari
        sampai = request.args.get("sampai") or date.today().isoformat()
        terlaris = self.trx_dao.produk_terlaris(dari, sampai, limit=5)
        return self.tampil("laporan.html", dari=dari, sampai=sampai,
                           ringkasan=self.trx_dao.ringkasan(dari, sampai),
                           terlaris=terlaris, maks=max([r["terjual"] for r in terlaris], default=1),
                           metode=self.trx_dao.per_metode(dari, sampai))
