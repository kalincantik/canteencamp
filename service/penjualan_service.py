"""Service: proses checkout (keranjang -> pembayaran -> transaksi -> struk)."""
from dao.produkDAO import ProdukDAO
from dao.transaksiDAO import TransaksiDAO
from model.keranjang import Keranjang
from model.pembayaran import PembayaranFactory
from model.transaksi import Transaksi
from util.struk_writer import StrukWriter


class PenjualanService:
    def __init__(self):
        self._produk_dao = ProdukDAO()
        self._trx_dao = TransaksiDAO()
        self._struk_writer = StrukWriter()

    def keranjang_dari_item(self, items) -> Keranjang:
        """items: [{id_produk, jumlah}] -> Keranjang (stok divalidasi oleh Keranjang)."""
        k = Keranjang()
        for it in items or []:
            p = self._produk_dao.cari_id(it["id_produk"])
            if p is None:
                raise LookupError("Produk tidak ditemukan")
            k.tambah_item(p, it["jumlah"])
        return k

    def checkout(self, keranjang: Keranjang, metode, bayar, kasir):
        """Return (transaksi, struk_tersimpan). Melempar ValueError / StokTidakCukupError bila gagal."""
        if keranjang.kosong():
            raise ValueError("Keranjang masih kosong")
        pay = PembayaranFactory.buat(metode, keranjang.hitung_total(), bayar)   # polymorphism
        if not pay.is_cukup():
            raise ValueError("Uang bayar kurang dari total belanja")
        t = Transaksi(None, "", "", kasir, pay)
        for d in keranjang.items:
            t.tambah_detail(d)
        self._trx_dao.simpan(t)
        return t, self._struk_writer.cetak_ke_file(t)
