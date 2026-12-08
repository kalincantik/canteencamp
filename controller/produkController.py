import sqlite3
from flask import request
from controller.base_controller import BaseController, ADMIN
from dao.errors import DataTerpakaiError
from dao.kategoriDAO import KategoriDAO
from dao.produkDAO import ProdukDAO
from service.stok_service import StokService
from model.kategori import Kategori
from model.produk import Produk


class ProdukController(BaseController):
    def __init__(self):
        super().__init__()
        self.dao = ProdukDAO()
        self.kategori_dao = KategoriDAO()
        self.stok_service = StokService()

    def daftar_route(self):
        return [
            ("/produk", "produk.index", self.index, ["GET"], ADMIN),
            ("/produk/simpan", "produk.simpan", self.simpan, ["POST"], ADMIN),
            ("/produk/hapus", "produk.hapus", self.hapus, ["POST"], ADMIN),
        ]

    def index(self):
        q = request.args.get("q", "").strip()
        kat = request.args.get("kategori", type=int)
        return self.tampil("produk.html", data=self.dao.cari(q, kat),
                           kategori=self.kategori_dao.semua(), q=q, kat=kat)

    def simpan(self):
        f = request.form
        try:
            id_produk = int(f["id_produk"]) if f.get("id_produk") else None
            p = Produk(id_produk, f.get("kode_produk"), f.get("nama_produk"),
                       f.get("harga", 0), f.get("stok") or 0,
                       Kategori(int(f.get("id_kategori", 0))))
            baru = id_produk is None
            self.dao.simpan(p)
            if baru:                                # stok awal juga tercatat di riwayat
                self.stok_service.catat_stok_awal(p, self.pengguna_sekarang())
            self.pesan("Produk disimpan")
        except sqlite3.IntegrityError:
            self.pesan("Kode produk sudah dipakai / kategori tidak valid", "error")
        except (ValueError, TypeError) as e:
            self.pesan(str(e) or "Input tidak valid", "error")
        return self.alihkan("produk.index")

    def hapus(self):
        try:
            self.dao.hapus(int(request.form.get("id_produk", 0)))
            self.pesan("Produk dihapus")
        except DataTerpakaiError:
            self.pesan("Produk tidak bisa dihapus karena sudah punya riwayat transaksi/stok", "error")
        return self.alihkan("produk.index")
