from dao.base_dao import BaseDAO
from model.kategori import Kategori


class KategoriDAO(BaseDAO[Kategori]):
    TABEL, PK, URUTAN = "kategori", "id_kategori", "nama_kategori"

    def _dari_row(self, r):
        return Kategori(r["id_kategori"], r["nama_kategori"])

    def simpan(self, k: Kategori) -> Kategori:
        if k.id_kategori is None:
            cur = self._db.jalankan("insert into kategori(nama_kategori) values (?)", (k.nama_kategori,))
            k.id_kategori = cur.lastrowid
        else:
            self._db.jalankan("update kategori set nama_kategori=? where id_kategori=?",
                              (k.nama_kategori, k.id_kategori))
        return k

    def jumlah_produk(self):
        """{id_kategori: jumlah produk}"""
        rows = self._db.ambil_semua("select id_kategori, count(*) n from produk group by id_kategori")
        return {r["id_kategori"]: r["n"] for r in rows}
