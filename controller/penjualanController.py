"""Transaksi penjualan: keranjang -> pembayaran -> struk."""
import os
from flask import request, session, abort, Response

from controller.base_controller import BaseController, SEMUA
from dao.errors import StokTidakCukupError
from dao.kategoriDAO import KategoriDAO
from dao.produkDAO import ProdukDAO
from dao.transaksiDAO import TransaksiDAO
from model.keranjang import Keranjang
from model.pembayaran import PembayaranFactory
from service.penjualan_service import PenjualanService
from util.struk_writer import StrukWriter, STRUK_DIR


class PenjualanController(BaseController):
    def __init__(self):
        super().__init__()
        self.produk_dao = ProdukDAO()
        self.kategori_dao = KategoriDAO()
        self.trx_dao = TransaksiDAO()
        self.struk_writer = StrukWriter()
        self.service = PenjualanService()

    def daftar_route(self):
        return [
            ("/penjualan", "penjualan.index", self.index, ["GET"], SEMUA),
            ("/penjualan/tambah", "penjualan.tambah", self.tambah, ["POST"], SEMUA),
            ("/penjualan/ubah-jumlah", "penjualan.ubah_jumlah", self.ubah_jumlah, ["POST"], SEMUA),
            ("/penjualan/hapus-item", "penjualan.hapus_item", self.hapus_item, ["POST"], SEMUA),
            ("/penjualan/kosongkan", "penjualan.kosongkan", self.kosongkan, ["POST"], SEMUA),
            ("/penjualan/bayar", "penjualan.bayar", self.bayar, ["POST"], SEMUA),
            ("/riwayat", "riwayat.index", self.riwayat, ["GET"], SEMUA),
            ("/struk/<kode>", "struk.lihat", self.struk, ["GET"], SEMUA),
            ("/struk/<kode>/unduh", "struk.unduh", self.unduh_struk, ["GET"], SEMUA),
        ]

    # ---------- keranjang (disimpan di session) ----------
    def _keranjang(self) -> Keranjang:
        return Keranjang.dari_session(session.get("keranjang"), self.produk_dao)

    def _simpan_keranjang(self, k: Keranjang):
        session["keranjang"] = k.ke_session()

    # ---------- halaman kasir ----------
    def index(self):
        q = request.args.get("q", "").strip()
        k = self._keranjang()
        return self.tampil("penjualan.html", produk=self.produk_dao.cari(q), q=q, keranjang=k,
                           total=k.hitung_total(), metode=PembayaranFactory.daftar())

    def tambah(self):
        k = self._keranjang()
        try:
            p = self.produk_dao.cari_id(int(request.form.get("id_produk", 0)))
            if p is None:
                raise ValueError("Produk tidak ditemukan")
            k.tambah_item(p, int(request.form.get("jumlah", 1)))
            self._simpan_keranjang(k)
        except ValueError as e:
            self.pesan(str(e), "error")
        return self.alihkan("penjualan.index", q=request.form.get("q", ""))

    def ubah_jumlah(self):
        k = self._keranjang()
        try:
            idx, delta = int(request.form["index"]), int(request.form["delta"])
            item = k.items[idx]
            if item.jumlah + delta < 1:
                k.hapus_item(idx)
            else:
                p = self.produk_dao.cari_id(item.produk.id_produk)
                if item.jumlah + delta > p.stok:
                    raise ValueError(f"Stok {p.nama_produk} tidak cukup (sisa {p.stok})")
                item.jumlah = item.jumlah + delta
            self._simpan_keranjang(k)
        except (ValueError, IndexError, KeyError) as e:
            self.pesan(str(e) or "Input tidak valid", "error")
        return self.alihkan("penjualan.index")

    def hapus_item(self):
        k = self._keranjang()
        k.hapus_item(int(request.form.get("index", -1)))
        self._simpan_keranjang(k)
        return self.alihkan("penjualan.index")

    def kosongkan(self):
        session.pop("keranjang", None)
        return self.alihkan("penjualan.index")

    # ---------- pembayaran + cetak struk ----------
    def bayar(self):
        k = self._keranjang()
        try:
            t, struk_ok = self.service.checkout(k, request.form.get("metode"),
                                                int(request.form.get("bayar") or 0),
                                                self.pengguna_sekarang())
        except (ValueError, StokTidakCukupError) as e:
            self.pesan(str(e), "error")
            return self.alihkan("penjualan.index")
        if not struk_ok:
            self.pesan("Transaksi tersimpan, tetapi file struk gagal dibuat", "error")
        session.pop("keranjang", None)
        self.pesan(f"Transaksi {t.kode_transaksi} berhasil")
        return self.alihkan("struk.lihat", kode=t.kode_transaksi)

    # ---------- riwayat & struk ----------
    def riwayat(self):
        user = self.pengguna_sekarang()
        scope = user.lingkup_transaksi()
        return self.tampil("riwayat.html", data=self.trx_dao.riwayat(scope))

    def _transaksi_boleh_dilihat(self, kode):
        t = self.trx_dao.cari_kode(kode)
        if t is None:
            abort(404)
        user = self.pengguna_sekarang()
        if not user.boleh_akses_transaksi(t):
            abort(403)
        return t

    def struk(self, kode):
        t = self._transaksi_boleh_dilihat(kode)
        path = os.path.join(STRUK_DIR, t.nama_berkas())
        if not os.path.exists(path):                 # buat ulang bila file hilang
            self.struk_writer.cetak_ke_file(t)
        return self.tampil("struk.html", t=t, teks=t.ke_teks(), berkas=os.path.relpath(path, os.path.dirname(STRUK_DIR)))

    def unduh_struk(self, kode):
        t = self._transaksi_boleh_dilihat(kode)
        return Response(t.ke_teks(), mimetype="text/plain",
                        headers={"Content-Disposition": f"attachment; filename={t.nama_berkas()}"})
