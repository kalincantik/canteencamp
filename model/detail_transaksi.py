class DetailTransaksi:
    def __init__(self, id_detail=None, produk=None, harga_satuan=0, jumlah=1):
        self.__id_detail = id_detail
        self.__produk = produk
        self.__harga_satuan = int(harga_satuan)
        self.jumlah = jumlah

    @property
    def id_detail(self): return self.__id_detail

    # pakai getter saja. Harga satuan = harga SAAT transaksi, tidak boleh berubah lagi
    @property
    def produk(self): return self.__produk

    @property
    def harga_satuan(self): return self.__harga_satuan

    @property
    def jumlah(self): return self.__jumlah

    @jumlah.setter
    def jumlah(self, v):
        v = int(v)
        if v < 1:
            raise ValueError("Jumlah minimal 1")
        self.__jumlah = v

    @property
    def subtotal(self) -> int:
        return self.hitung_subtotal()

    def hitung_subtotal(self) -> int:
        return self.harga_satuan * self.jumlah