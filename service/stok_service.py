"""Service: aturan perubahan stok. Dipakai oleh controller HTML maupun controller API,
sehingga logikanya cukup ditulis satu kali."""
from config.koneksi import KoneksiDB
from dao.produkDAO import ProdukDAO
from dao.riwayatStokDAO import RiwayatStokDAO
from model.riwayat_stok import RiwayatStok
from util.format import sekarang


class StokService:
    def __init__(self):
        self._db = KoneksiDB()
        self._produk_dao = ProdukDAO()
        self._riwayat_dao = RiwayatStokDAO()

    def ubah(self, id_produk, jenis, nilai, user, keterangan=""):
        """MASUK: tambah stok sebanyak `nilai`. PENYESUAIAN: stok menjadi `nilai` (stok opname).
        Stok dan riwayat disimpan bersama (atomik). Return (produk, stok_lama, stok_baru)."""
        with self._db.transaksi():
            p = self._produk_dao.cari_id(id_produk)
            if p is None:
                raise LookupError("Produk tidak ditemukan")
            if jenis == "MASUK":
                if nilai < 1:
                    raise ValueError("Jumlah stok masuk minimal 1")
                baru, catat = p.stok + nilai, nilai
            elif jenis == "PENYESUAIAN":
                if nilai < 0:
                    raise ValueError("Stok tidak boleh negatif")
                baru, catat = nilai, abs(nilai - p.stok)
            else:
                raise ValueError("Jenis perubahan harus MASUK atau PENYESUAIAN")
            lama = p.stok
            self._produk_dao.set_stok(p.id_produk, baru)
            self._riwayat_dao.simpan(RiwayatStok(
                None, p, user, jenis, catat, lama, baru,
                (keterangan or "").strip() or ("Barang masuk" if jenis == "MASUK" else "Penyesuaian stok"),
                sekarang()))
        return p, lama, baru

    def catat_stok_awal(self, produk, user):
        """Dipanggil setelah produk baru disimpan dengan stok > 0."""
        if produk.stok > 0:
            self._riwayat_dao.simpan(RiwayatStok(
                None, produk, user, "MASUK", produk.stok, 0, produk.stok,
                "Stok awal produk baru", sekarang()))
