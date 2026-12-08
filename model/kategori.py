class Kategori:
    def __init__(self, id_kategori=None, nama_kategori="-"):
        self.__id_kategori = id_kategori
        self.nama_kategori = nama_kategori

    @property
    def id_kategori(self): return self.__id_kategori

    @id_kategori.setter
    def id_kategori(self, v): self.__id_kategori = v

    @property
    def nama_kategori(self): return self.__nama

    @nama_kategori.setter
    def nama_kategori(self, v):
        v = (v or "").strip()
        if not v:
            raise ValueError("Nama kategori tidak boleh kosong")
        self.__nama = v
