import sqlite3
from flask import request
from controller.base_controller import BaseController, ADMIN
from dao.errors import DataTerpakaiError
from dao.kategoriDAO import KategoriDAO
from model.kategori import Kategori


class KategoriController(BaseController):
    def __init__(self):
        super().__init__()
        self.dao = KategoriDAO()

    def daftar_route(self):
        return [
            ("/kategori", "kategori.index", self.index, ["GET"], ADMIN),
            ("/kategori/simpan", "kategori.simpan", self.simpan, ["POST"], ADMIN),
            ("/kategori/hapus", "kategori.hapus", self.hapus, ["POST"], ADMIN),
        ]

    def index(self):
        return self.tampil("kategori.html", data=self.dao.semua(), jumlah=self.dao.jumlah_produk())

    def simpan(self):
        try:
            idk = request.form.get("id_kategori")
            self.dao.simpan(Kategori(int(idk) if idk else None, request.form.get("nama_kategori")))
            self.pesan("Kategori disimpan")
        except sqlite3.IntegrityError:
            self.pesan("Nama kategori sudah ada", "error")
        except ValueError as e:
            self.pesan(str(e), "error")
        return self.alihkan("kategori.index")

    def hapus(self):
        try:
            self.dao.hapus(int(request.form.get("id_kategori", 0)))
            self.pesan("Kategori dihapus")
        except DataTerpakaiError:
            self.pesan("Kategori masih dipakai produk, tidak bisa dihapus", "error")
        return self.alihkan("kategori.index")
