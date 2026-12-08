"""API data master: kategori, produk, pengguna."""
from flask import request
from controller.api.base_api import BaseApiController, ApiError, bulat
from controller.base_controller import ADMIN, SEMUA
from dao.kategoriDAO import KategoriDAO
from dao.produkDAO import ProdukDAO
from model.kategori import Kategori
from model.produk import Produk
from service.pengguna_service import PenggunaService
from service.stok_service import StokService
from util.serializer import kategori_dict, produk_dict, user_dict


class KategoriApiController(BaseApiController):
    def __init__(self):
        super().__init__()
        self.dao = KategoriDAO()

    def daftar_route(self):
        return [
            ("/api/kategori", "api.kategori_list", self.daftar, ["GET"], SEMUA),
            ("/api/kategori", "api.kategori_tambah", self.tambah, ["POST"], ADMIN),
            ("/api/kategori/<int:id_>", "api.kategori_ubah", self.ubah, ["PUT"], ADMIN),
            ("/api/kategori/<int:id_>", "api.kategori_hapus", self.hapus, ["DELETE"], ADMIN),
        ]

    def daftar(self):
        n = self.dao.jumlah_produk()
        return [kategori_dict(k, n.get(k.id_kategori, 0)) for k in self.dao.semua()]

    def tambah(self):
        k = self.dao.simpan(Kategori(None, self.body().get("nama_kategori")))
        return kategori_dict(k), 201

    def ubah(self, id_):
        if self.dao.cari_id(id_) is None:
            raise LookupError("Kategori tidak ditemukan")
        return kategori_dict(self.dao.simpan(Kategori(id_, self.body().get("nama_kategori"))))

    def hapus(self, id_):
        if not self.dao.hapus(id_):
            raise LookupError("Kategori tidak ditemukan")
        return {"ok": True}


class ProdukApiController(BaseApiController):
    def __init__(self):
        super().__init__()
        self.dao = ProdukDAO()
        self.stok_service = StokService()

    def daftar_route(self):
        return [
            ("/api/produk", "api.produk_list", self.daftar, ["GET"], SEMUA),
            ("/api/produk/<int:id_>", "api.produk_detail", self.detail, ["GET"], SEMUA),
            ("/api/produk", "api.produk_tambah", self.tambah, ["POST"], ADMIN),
            ("/api/produk/<int:id_>", "api.produk_ubah", self.ubah, ["PUT"], ADMIN),
            ("/api/produk/<int:id_>", "api.produk_hapus", self.hapus, ["DELETE"], ADMIN),
        ]

    def daftar(self):
        data = self.dao.cari(request.args.get("cari", "").strip(), request.args.get("kategori", type=int),
                             request.args.get("tersedia") in ("1", "true"))
        return [produk_dict(p) for p in data]

    def detail(self, id_):
        p = self.dao.cari_id(id_)
        if p is None:
            raise LookupError("Produk tidak ditemukan")
        return produk_dict(p)

    def _bangun(self, d, id_=None, stok=0):
        return Produk(id_, d.get("kode_produk"), d.get("nama_produk"), bulat(d, "harga", "Harga"),
                      stok, Kategori(bulat(d, "id_kategori", "Kategori", 1)))

    def tambah(self):
        d = self.body()
        p = self._bangun(d, None, bulat(d, "stok", "Stok", 0, wajib=False) or 0)
        self.dao.simpan(p)
        self.stok_service.catat_stok_awal(p, self.pengguna_sekarang())
        return produk_dict(self.dao.cari_id(p.id_produk)), 201

    def ubah(self, id_):
        """Data produk saja. Stok TIDAK bisa diubah di sini; pakai POST /api/stok agar tercatat."""
        if self.dao.cari_id(id_) is None:
            raise LookupError("Produk tidak ditemukan")
        self.dao.simpan(self._bangun(self.body(), id_))
        return produk_dict(self.dao.cari_id(id_))

    def hapus(self, id_):
        if not self.dao.hapus(id_):
            raise LookupError("Produk tidak ditemukan")
        return {"ok": True}


class PenggunaApiController(BaseApiController):
    def __init__(self):
        super().__init__()
        self.service = PenggunaService()

    def daftar_route(self):
        return [
            ("/api/pengguna", "api.pengguna_list", self.daftar, ["GET"], ADMIN),
            ("/api/pengguna", "api.pengguna_tambah", self.tambah, ["POST"], ADMIN),
            ("/api/pengguna/<int:id_>", "api.pengguna_ubah", self.ubah, ["PUT"], ADMIN),
            ("/api/pengguna/<int:id_>", "api.pengguna_hapus", self.hapus, ["DELETE"], ADMIN),
        ]

    def daftar(self):
        return [user_dict(u) for u in self._user_dao.semua()]

    def _simpan(self, id_=None):
        d = self.body()
        if id_ and self._user_dao.cari_id(id_) is None:
            raise LookupError("Pengguna tidak ditemukan")
        lama = self._user_dao.cari_id(id_) if id_ else None
        u = self.service.simpan(                      # field yang tidak dikirim memakai nilai lama
            self.pengguna_sekarang(), d.get("username", lama.username if lama else None),
            d.get("nama_lengkap", lama.nama_lengkap if lama else None),
            d.get("role", lama.role if lama else "KASIR"), d.get("password"),
            1 if d.get("status", lama.status if lama else 1) else 0, id_)
        return user_dict(u)

    def tambah(self):
        return self._simpan(), 201

    def ubah(self, id_):
        return self._simpan(id_)

    def hapus(self, id_):
        self.service.hapus(self.pengguna_sekarang(), id_)
        return {"ok": True}
