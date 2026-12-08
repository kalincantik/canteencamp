from flask import request
from controller.base_controller import BaseController, ADMIN
from dao.produkDAO import ProdukDAO
from dao.riwayatStokDAO import RiwayatStokDAO
from service.stok_service import StokService


class StokController(BaseController):
    def __init__(self):
        super().__init__()
        self.produk_dao = ProdukDAO()
        self.riwayat_dao = RiwayatStokDAO()
        self.service = StokService()

    def daftar_route(self):
        return [
            ("/stok", "stok.index", self.index, ["GET"], ADMIN),
            ("/stok/ubah", "stok.ubah", self.ubah, ["POST"], ADMIN),
        ]

    def index(self):
        id_p = request.args.get("produk", type=int)
        return self.tampil("stok.html", produk=self.produk_dao.semua(),
                           riwayat=self.riwayat_dao.terbaru(60, id_p), filter_produk=id_p)

    def ubah(self):
        f = request.form
        try:
            p, lama, baru = self.service.ubah(int(f.get("id_produk", 0)), f.get("jenis"),
                                              int(f.get("jumlah", "")), self.pengguna_sekarang(),
                                              f.get("keterangan", ""))
            self.pesan(f"Stok {p.nama_produk}: {lama} -> {baru}")
        except (ValueError, LookupError) as e:
            self.pesan(str(e) or "Input tidak valid", "error")
        return self.alihkan("stok.index")
