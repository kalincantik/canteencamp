from interface.idapat_dicetak import IDapatDicetak
from util.format import angka

LEBAR = 32


def _kanan(kiri, kanan):
    return kiri + " " * max(1, LEBAR - len(kiri) - len(kanan)) + kanan


class Transaksi(IDapatDicetak):
    """Composition: Transaksi memiliki 1 Pembayaran dan 1..* DetailTransaksi."""

    def __init__(self, id_transaksi=None, kode_transaksi="", tanggal="", kasir=None, pembayaran=None):
        self.__id_transaksi = id_transaksi
        self.__kode_transaksi = kode_transaksi
        self.__tanggal = tanggal
        self.__kasir = kasir
        self.__pembayaran = pembayaran
        self.__daftar_detail = []

    @property
    def kode_transaksi(self): return self.__kode_transaksi

    @kode_transaksi.setter
    def kode_transaksi(self, v): self.__kode_transaksi = v

    @property
    def tanggal(self): return self.__tanggal

    @tanggal.setter
    def tanggal(self, v): self.__tanggal = v

    @property
    def kasir(self): return self.__kasir

    @property
    def pembayaran(self): return self.__pembayaran
    @property
    def id_transaksi(self): return self.__id_transaksi

    @id_transaksi.setter
    def id_transaksi(self, v): self.__id_transaksi = v

    @property
    def daftar_detail(self): return list(self.__daftar_detail)

    @property
    def total(self): return self.hitung_total()

    def tambah_detail(self, d):
        self.__daftar_detail.append(d)

    def hitung_total(self) -> float:
        return sum(d.hitung_subtotal() for d in self.__daftar_detail)

    # ---- implementasi interface IDapatDicetak ----
    def nama_berkas(self) -> str:
        return f"{self.kode_transaksi}.txt"

    def ke_teks(self) -> str:
        g = "-" * LEBAR
        b = ["CANTEEN CAMP".center(LEBAR), "Struk Pembelian Kantin".center(LEBAR), g,
             f"Kode    : {self.kode_transaksi}",
             f"Tanggal : {self.tanggal}",
             f"Kasir   : {self.kasir.nama_lengkap if self.kasir else '-'}", g]
        for d in self.__daftar_detail:
            b.append(d.produk.nama_produk[:LEBAR])
            b.append(_kanan(f"  {d.jumlah} x {angka(d.harga_satuan)}", angka(d.hitung_subtotal())))
        p = self.pembayaran
        b += [g, _kanan("TOTAL", angka(self.hitung_total())),
              _kanan(f"BAYAR ({p.metode})", angka(p.bayar)),
              _kanan("KEMBALI", angka(p.hitung_kembalian())), g,
              "Terima kasih".center(LEBAR), ""]
        return "\n".join(b)