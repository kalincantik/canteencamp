class RiwayatStok:
    JENIS = ("MASUK", "KELUAR", "PENYESUAIAN")

    def __init__(self, id_riwayat=None, produk=None, user=None, jenis="MASUK", jumlah=0,
                 stok_sebelum=0, stok_sesudah=0, keterangan="", tanggal=""):
        self.__id_riwayat = id_riwayat
        self.__produk = produk
        self.__user = user
        self.jenis = jenis
        self.__jumlah = int(jumlah)
        self.__stok_sebelum = int(stok_sebelum)
        self.__stok_sesudah = int(stok_sesudah)
        self.__keterangan = keterangan             
        self.__tanggal = tanggal                  

    # pakai getter saja (tanpa setter) karena riwayat adalah catatan yang tidak boleh diubah
    @property
    def id_riwayat(self): return self.__id_riwayat

    @property
    def produk(self): return self.__produk

    @property
    def user(self): return self.__user

    @property
    def jumlah(self): return self.__jumlah

    @property
    def stok_sebelum(self): return self.__stok_sebelum

    @property
    def stok_sesudah(self): return self.__stok_sesudah

    @property
    def keterangan(self): return self.__keterangan

    @property
    def tanggal(self): return self.__tanggal
    # >>> sampai sini

    @property
    def jenis(self): return self.__jenis

    @jenis.setter
    def jenis(self, v):
        if v not in self.JENIS:
            raise ValueError("Jenis riwayat stok tidak valid")
        self.__jenis = v