from dao.base_dao import BaseDAO
from model.produk import Produk
from model.riwayat_stok import RiwayatStok
from model.user import UserFactory
from util.format import sekarang


class RiwayatStokDAO(BaseDAO[RiwayatStok]):
    TABEL, PK, URUTAN = "riwayat_stok", "id_riwayat", "id_riwayat desc"

    def _dari_row(self, r):
        produk = Produk(r["id_produk"], r["kode_produk"], r["nama_produk"], 0, 0) \
            if "kode_produk" in r.keys() else None
        user = UserFactory.buat(r["role"], id_user=r["id_user"], nama_lengkap=r["nama_lengkap"],
                                username=r["username"]) if "role" in r.keys() else None
        return RiwayatStok(r["id_riwayat"], produk, user, r["jenis"], r["jumlah"],
                           r["stok_sebelum"], r["stok_sesudah"], r["keterangan"], r["tanggal"])

    def simpan(self, h: RiwayatStok) -> RiwayatStok:
        self._db.jalankan(
            "insert into riwayat_stok(id_produk,id_user,jenis,jumlah,stok_sebelum,stok_sesudah,keterangan,tanggal)"
            " values (?,?,?,?,?,?,?,?)",
            (h.produk.id_produk, h.user.id_user, h.jenis, h.jumlah, h.stok_sebelum,
             h.stok_sesudah, h.keterangan, h.tanggal or sekarang()))
        return h

    def terbaru(self, limit=50, id_produk=None):
        sql = ("select h.*, p.kode_produk, p.nama_produk, u.username, u.nama_lengkap, u.role "
               "from riwayat_stok h join produk p on p.id_produk=h.id_produk "
               "join users u on u.id_user=h.id_user ")
        par = []
        if id_produk:
            sql += "where h.id_produk=? "
            par.append(id_produk)
        sql += "order by h.id_riwayat desc limit ?"
        par.append(limit)
        return [self._dari_row(r) for r in self._db.ambil_semua(sql, par)]
