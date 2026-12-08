"""API stok, transaksi penjualan, dan laporan."""
from datetime import date
from flask import Response, request

from controller.api.base_api import BaseApiController, ApiError, bulat
from controller.base_controller import ADMIN, SEMUA
from dao.riwayatStokDAO import RiwayatStokDAO
from dao.transaksiDAO import TransaksiDAO
from service.penjualan_service import PenjualanService
from service.stok_service import StokService
from util.serializer import produk_dict, riwayat_dict, transaksi_dict


class StokApiController(BaseApiController):
    def __init__(self):
        super().__init__()
        self.service = StokService()
        self.riwayat_dao = RiwayatStokDAO()

    def daftar_route(self):
        return [
            ("/api/stok", "api.stok_ubah", self.ubah, ["POST"], ADMIN),
            ("/api/stok/riwayat", "api.stok_riwayat", self.riwayat, ["GET"], ADMIN),
        ]

    def ubah(self):
        d = self.body()
        jenis = d.get("jenis")
        nilai = bulat(d, "stok_baru" if jenis == "PENYESUAIAN" else "jumlah",
                      "Stok baru" if jenis == "PENYESUAIAN" else "Jumlah", 0)
        p, lama, baru = self.service.ubah(bulat(d, "id_produk", "Produk", 1), jenis, nilai,
                                          self.pengguna_sekarang(), d.get("keterangan", ""))
        return {"id_produk": p.id_produk, "nama_produk": p.nama_produk, "stok_lama": lama, "stok_baru": baru}

    def riwayat(self):
        return [riwayat_dict(h) for h in
                self.riwayat_dao.terbaru(request.args.get("limit", 100, type=int),
                                         request.args.get("id_produk", type=int))]


class TransaksiApiController(BaseApiController):
    def __init__(self):
        super().__init__()
        self.dao = TransaksiDAO()
        self.service = PenjualanService()

    def daftar_route(self):
        return [
            ("/api/transaksi", "api.transaksi_bayar", self.bayar, ["POST"], SEMUA),
            ("/api/transaksi", "api.transaksi_list", self.daftar, ["GET"], SEMUA),
            ("/api/transaksi/<kode>", "api.transaksi_detail", self.detail, ["GET"], SEMUA),
            ("/api/transaksi/<kode>/struk", "api.transaksi_struk", self.struk, ["GET"], SEMUA),
        ]

    def bayar(self):
        d = self.body()
        items = d.get("items")
        if not isinstance(items, list) or not items:
            raise ApiError("items wajib berisi minimal 1 produk")
        daftar = [{"id_produk": bulat(i, "id_produk", "Produk", 1), "jumlah": bulat(i, "jumlah", "Jumlah", 1)}
                  for i in items if isinstance(i, dict)]
        keranjang = self.service.keranjang_dari_item(daftar)
        t, struk_ok = self.service.checkout(keranjang, d.get("metode"),
                                            bulat(d, "bayar", "Bayar", 0, wajib=False) or 0,
                                            self.pengguna_sekarang())
        hasil = transaksi_dict(t, True)
        hasil["struk"] = t.ke_teks()
        hasil["file_struk"] = f"struk/{t.nama_berkas()}" if struk_ok else None
        return hasil, 201

    def _boleh(self, kode):
        t = self.dao.cari_kode(kode)
        if t is None:
            raise LookupError("Transaksi tidak ditemukan")
        u = self.pengguna_sekarang()
        if not u.boleh_akses_transaksi(t):
            raise ApiError("Anda tidak memiliki akses ke transaksi ini", 403)
        return t

    def daftar(self):
        u = self.pengguna_sekarang()
        return [transaksi_dict(t) for t in self.dao.riwayat(u.lingkup_transaksi())]

    def detail(self, kode):
        return transaksi_dict(self._boleh(kode), True)

    def struk(self, kode):
        t = self._boleh(kode)
        return Response(t.ke_teks(), mimetype="text/plain",
                        headers={"Content-Disposition": f"attachment; filename={t.nama_berkas()}"})


class LaporanApiController(BaseApiController):
    def __init__(self):
        super().__init__()
        self.dao = TransaksiDAO()

    def daftar_route(self):
        return [("/api/laporan", "api.laporan", self.laporan, ["GET"], ADMIN)]

    def laporan(self):
        dari = request.args.get("dari") or date.today().replace(day=1).isoformat()
        sampai = request.args.get("sampai") or date.today().isoformat()
        return {"dari": dari, "sampai": sampai,
                "ringkasan": self.dao.ringkasan(dari, sampai),
                "produk_terlaris": self.dao.produk_terlaris(dari, sampai, limit=10),
                "per_metode": self.dao.per_metode(dari, sampai)}
