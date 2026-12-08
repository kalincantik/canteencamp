from dao.base_dao import BaseDAO
from dao.errors import StokTidakCukupError
from dao.produkDAO import ProdukDAO
from dao.riwayatStokDAO import RiwayatStokDAO
from model.detail_transaksi import DetailTransaksi
from model.pembayaran import PembayaranFactory
from model.produk import Produk
from model.riwayat_stok import RiwayatStok
from model.transaksi import Transaksi
from model.user import UserFactory
from util.format import sekarang

_SELECT = ("select t.*, u.username, u.nama_lengkap, u.role from transaksi t "
           "join users u on u.id_user = t.id_user ")


class TransaksiDAO(BaseDAO[Transaksi]):
    TABEL, PK = "transaksi", "id_transaksi"

    def __init__(self):
        super().__init__()
        self._produk_dao = ProdukDAO()
        self._riwayat_dao = RiwayatStokDAO()

    # ---------- mapping ----------
    def _dari_row(self, r) -> Transaksi:
        kasir = UserFactory.buat(r["role"], id_user=r["id_user"], username=r["username"],
                                 nama_lengkap=r["nama_lengkap"])
        pay = PembayaranFactory.buat(r["metode_bayar"], r["total"], r["bayar"])
        t = Transaksi(r["id_transaksi"], r["kode_transaksi"], r["tanggal"], kasir, pay)
        return t

    def cari_id(self, id_):
        r = self._db.ambil_satu(_SELECT + "where t.id_transaksi=?", (id_,))
        return self._muat_detail(self._dari_row(r)) if r else None

    def cari_kode(self, kode):
        r = self._db.ambil_satu(_SELECT + "where t.kode_transaksi=?", (kode,))
        return self._muat_detail(self._dari_row(r)) if r else None

    def _muat_detail(self, t: Transaksi) -> Transaksi:
        rows = self._db.ambil_semua(
            "select d.*, p.kode_produk, p.nama_produk from detail_transaksi d "
            "join produk p on p.id_produk=d.id_produk where d.id_transaksi=? order by d.id_detail",
            (t.id_transaksi,))
        for r in rows:
            p = Produk(r["id_produk"], r["kode_produk"], r["nama_produk"], r["harga_satuan"], 0)
            t.tambah_detail(DetailTransaksi(r["id_detail"], p, r["harga_satuan"], r["jumlah"]))
        return t

    # ---------- daftar ----------
    def semua(self):
        return self.riwayat()

    def riwayat(self, id_user=None, limit=200):
        sql, par = _SELECT, []
        if id_user:
            sql += "where t.id_user=? "
            par.append(id_user)
        sql += "order by t.id_transaksi desc limit ?"
        par.append(limit)
        return [self._dari_row(r) for r in self._db.ambil_semua(sql, par)]

    # ---------- simpan transaksi (ATOMIK) ----------
    def simpan(self, t: Transaksi) -> Transaksi:
        """Satu transaksi database: insert transaksi + detail, kurangi stok,
        catat riwayat stok. Jika salah satu gagal, SEMUA dibatalkan."""
        with self._db.transaksi():
            t.kode_transaksi = self._buat_kode()
            t.tanggal = sekarang()
            cur = self._db.jalankan(
                "insert into transaksi(kode_transaksi,tanggal,id_user,total,metode_bayar,bayar,kembalian)"
                " values (?,?,?,?,?,?,?)",
                (t.kode_transaksi, t.tanggal, t.kasir.id_user, t.hitung_total(),
                 t.pembayaran.metode, t.pembayaran.bayar, t.pembayaran.hitung_kembalian()))
            t.id_transaksi = cur.lastrowid
            for d in t.daftar_detail:
                p = d.produk
                sebelum = self._produk_dao.cari_id(p.id_produk).stok
                if not self._produk_dao.kurangi_stok_aman(p.id_produk, d.jumlah):
                    raise StokTidakCukupError(f"Stok {p.nama_produk} tidak cukup (sisa {sebelum})")
                self._db.jalankan(
                    "insert into detail_transaksi(id_transaksi,id_produk,harga_satuan,jumlah,subtotal)"
                    " values (?,?,?,?,?)",
                    (t.id_transaksi, p.id_produk, d.harga_satuan, d.jumlah, d.hitung_subtotal()))
                self._riwayat_dao.simpan(RiwayatStok(
                    None, p, t.kasir, "KELUAR", d.jumlah, sebelum, sebelum - d.jumlah,
                    f"Penjualan {t.kode_transaksi}", t.tanggal))
        return t

    def _buat_kode(self):
        hari = sekarang()[:10]
        n = self._db.ambil_satu("select count(*) from transaksi where date(tanggal)=?", (hari,))[0]
        return f"TRX-{hari.replace('-', '')}-{n + 1:03d}"

    # ---------- statistik (dashboard & laporan) ----------
    @staticmethod
    def _filter(dari, sampai, id_user):
        w, par = "where 1=1 ", []
        if dari:
            w += "and date(t.tanggal) >= ? "; par.append(dari)
        if sampai:
            w += "and date(t.tanggal) <= ? "; par.append(sampai)
        if id_user:
            w += "and t.id_user = ? "; par.append(id_user)
        return w, par

    def ringkasan(self, dari=None, sampai=None, id_user=None):
        w, par = self._filter(dari, sampai, id_user)
        r = self._db.ambil_satu(
            f"select coalesce(sum(total),0) omzet, count(*) jumlah from transaksi t {w}", par)
        omzet, jumlah = r["omzet"], r["jumlah"]
        return {"omzet": omzet, "jumlah": jumlah, "rata2": (omzet // jumlah) if jumlah else 0}

    def produk_terlaris(self, dari=None, sampai=None, id_user=None, limit=5):
        w, par = self._filter(dari, sampai, id_user)
        rows = self._db.ambil_semua(
            "select p.nama_produk nama, sum(d.jumlah) terjual from detail_transaksi d "
            "join transaksi t on t.id_transaksi=d.id_transaksi "
            f"join produk p on p.id_produk=d.id_produk {w} "
            "group by p.id_produk order by terjual desc, nama limit ?", par + [limit])
        return [dict(r) for r in rows]

    def per_metode(self, dari=None, sampai=None, id_user=None):
        w, par = self._filter(dari, sampai, id_user)
        rows = self._db.ambil_semua(
            f"select metode_bayar metode, count(*) jumlah, sum(total) omzet from transaksi t {w} "
            "group by metode_bayar order by omzet desc", par)
        return [dict(r) for r in rows]
