"""Keranjang belanja (agregasi dari DetailTransaksi, ada di class diagram)."""
from model.detail_transaksi import DetailTransaksi


class Keranjang:
    def __init__(self):
        self.__items = []          # List[DetailTransaksi]

    @property
    def items(self): return list(self.__items)

    def kosong(self) -> bool:
        return not self.__items

    def tambah_item(self, produk, jumlah=1):
        jumlah = int(jumlah)
        for d in self.__items:
            if d.produk.id_produk == produk.id_produk:
                if d.jumlah + jumlah > produk.stok:
                    raise ValueError(f"Stok {produk.nama_produk} tidak cukup (sisa {produk.stok})")
                d.jumlah += jumlah
                return
        if jumlah > produk.stok:
            raise ValueError(f"Stok {produk.nama_produk} tidak cukup (sisa {produk.stok})")
        self.__items.append(DetailTransaksi(None, produk, produk.harga, jumlah))

    def hapus_item(self, index: int):
        if 0 <= index < len(self.__items):
            del self.__items[index]

    def hitung_total(self) -> int:
        return sum(d.hitung_subtotal() for d in self.__items)

    def kosongkan(self):
        self.__items.clear()

    # ---- simpan/muat dari session web ----
    def ke_session(self) -> list:
        return [{"id": d.produk.id_produk, "jumlah": d.jumlah} for d in self.__items]

    @classmethod
    def dari_session(cls, data, produk_dao) -> "Keranjang":
        k = cls()
        for row in data or []:
            p = produk_dao.cari_id(row["id"])
            if p is not None and p.stok > 0:
                try:
                    k.tambah_item(p, min(row["jumlah"], p.stok))
                except ValueError:
                    pass
        return k
