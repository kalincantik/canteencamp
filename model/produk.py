from model.kategori import Kategori


class Produk:
    BATAS_STOK_MENIPIS = 5

    def __init__(self, id_produk=None, kode_produk="", nama_produk="", harga=0, stok=0, kategori=None):
        self.__id_produk = id_produk
        self.__stok = 0
        self.__harga = 0
        self.kode_produk = kode_produk
        self.nama_produk = nama_produk
        self.harga = harga
        self.stok = stok
        self.__kategori = kategori or Kategori()

    @property
    def id_produk(self): return self.__id_produk

    @id_produk.setter
    def id_produk(self, v): self.__id_produk = v
    
    @property
    def kategori(self): return self.__kategori

    @kategori.setter
    def kategori(self, v):
        if not isinstance(v, Kategori):
            raise ValueError("Kategori tidak valid")
        self.__kategori = v
    @property
    def kode_produk(self): return self.__kode

    @kode_produk.setter
    def kode_produk(self, v):
        v = (v or "").strip().upper()
        if not v:
            raise ValueError("Kode produk tidak boleh kosong")
        self.__kode = v

    @property
    def nama_produk(self): return self.__nama

    @nama_produk.setter
    def nama_produk(self, v):
        v = (v or "").strip()
        if not v:
            raise ValueError("Nama produk tidak boleh kosong")
        self.__nama = v

    @property
    def harga(self): return self.__harga

    @harga.setter
    def harga(self, v):
        v = int(v)
        if v < 0:
            raise ValueError("Harga tidak boleh negatif")
        self.__harga = v

    @property
    def stok(self): return self.__stok

    @stok.setter
    def stok(self, v):
        v = int(v)
        if v < 0:
            raise ValueError("Stok tidak boleh negatif")
        self.__stok = v

    # ---- perilaku ----
    def tersedia(self, jumlah=1) -> bool:
        return self.__stok >= jumlah

    @property
    def stok_menipis(self) -> bool:
        return self.__stok <= self.BATAS_STOK_MENIPIS