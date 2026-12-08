from dao.base_dao import BaseDAO
from model.kategori import Kategori
from model.produk import Produk

_SELECT = ("select p.*, k.nama_kategori from produk p "
           "join kategori k on k.id_kategori = p.id_kategori ")


class ProdukDAO(BaseDAO[Produk]):
    TABEL, PK = "produk", "id_produk"

    def _dari_row(self, r) -> Produk:
        nama_kat = r["nama_kategori"] if "nama_kategori" in r.keys() else ""
        return Produk(r["id_produk"], r["kode_produk"], r["nama_produk"], r["harga"], r["stok"],
                      Kategori(r["id_kategori"], nama_kat or "-"))

    def semua(self):
        return self.cari()

    def cari_id(self, id_):
        r = self._db.ambil_satu(_SELECT + "where p.id_produk=?", (id_,))
        return self._dari_row(r) if r else None

    def cari(self, kata="", id_kategori=None, hanya_tersedia=False):
        """Pencarian berdasarkan nama ATAU kode produk."""
        sql, par = _SELECT + "where 1=1 ", []
        if kata:
            sql += "and (p.nama_produk like ? or p.kode_produk like ?) "
            par += [f"%{kata}%", f"%{kata}%"]
        if id_kategori:
            sql += "and p.id_kategori=? "
            par.append(id_kategori)
        if hanya_tersedia:
            sql += "and p.stok > 0 "
        sql += "order by p.nama_produk"
        return [self._dari_row(r) for r in self._db.ambil_semua(sql, par)]

    def simpan(self, p: Produk) -> Produk:
        """Insert/update data produk. Kolom stok TIDAK diubah di sini saat update;
        perubahan stok harus lewat riwayat stok (StokService / StokController)."""
        if p.id_produk is None:
            cur = self._db.jalankan(
                "insert into produk(kode_produk,nama_produk,id_kategori,harga,stok) values (?,?,?,?,?)",
                (p.kode_produk, p.nama_produk, p.kategori.id_kategori, p.harga, p.stok))
            p.id_produk = cur.lastrowid
        else:
            self._db.jalankan(
                "update produk set kode_produk=?, nama_produk=?, id_kategori=?, harga=? where id_produk=?",
                (p.kode_produk, p.nama_produk, p.kategori.id_kategori, p.harga, p.id_produk))
        return p

    def stok_menipis(self, batas=Produk.BATAS_STOK_MENIPIS, limit=5):
        rows = self._db.ambil_semua(_SELECT + "where p.stok <= ? order by p.stok, p.nama_produk limit ?",
                                    (batas, limit))
        return [self._dari_row(r) for r in rows]

    def hitung_menipis(self, batas=Produk.BATAS_STOK_MENIPIS):
        return self._db.ambil_satu("select count(*) from produk where stok <= ?", (batas,))[0]

    def hitung(self):
        return self._db.ambil_satu("select count(*) from produk")[0]

    def set_stok(self, id_produk, stok_baru):
        self._db.jalankan("update produk set stok=? where id_produk=?", (stok_baru, id_produk))

    def kurangi_stok_aman(self, id_produk, jumlah) -> bool:
        """Kurangi stok hanya jika masih cukup (atomik)."""
        cur = self._db.jalankan(
            "update produk set stok = stok - ? where id_produk=? and stok >= ?",
            (jumlah, id_produk, jumlah))
        return cur.rowcount > 0
