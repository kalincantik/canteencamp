"""Mengubah objek model menjadi dict (untuk dikirim sebagai JSON ke frontend)."""


def user_dict(u, dengan_menu=False):
    d = {"id_user": u.id_user, "username": u.username, "nama_lengkap": u.nama_lengkap,
         "role": u.role, "status": u.status, "hak_akses": u.get_hak_akses()}
    if dengan_menu:
        d["menu"] = u.menu_diizinkan()
    return d


def kategori_dict(k, jumlah_produk=None):
    d = {"id_kategori": k.id_kategori, "nama_kategori": k.nama_kategori}
    if jumlah_produk is not None:
        d["jumlah_produk"] = jumlah_produk
    return d


def produk_dict(p):
    return {"id_produk": p.id_produk, "kode_produk": p.kode_produk, "nama_produk": p.nama_produk,
            "harga": p.harga, "stok": p.stok, "stok_menipis": p.stok_menipis,
            "kategori": {"id_kategori": p.kategori.id_kategori, "nama_kategori": p.kategori.nama_kategori}}


def riwayat_dict(h):
    return {"id_riwayat": h.id_riwayat, "tanggal": h.tanggal, "jenis": h.jenis, "jumlah": h.jumlah,
            "stok_sebelum": h.stok_sebelum, "stok_sesudah": h.stok_sesudah, "keterangan": h.keterangan,
            "produk": {"id_produk": h.produk.id_produk, "kode_produk": h.produk.kode_produk,
                       "nama_produk": h.produk.nama_produk},
            "user": {"id_user": h.user.id_user, "nama_lengkap": h.user.nama_lengkap}}


def transaksi_dict(t, dengan_detail=False):
    p = t.pembayaran
    d = {"id_transaksi": t.id_transaksi, "kode_transaksi": t.kode_transaksi, "tanggal": t.tanggal,
         "kasir": {"id_user": t.kasir.id_user, "nama_lengkap": t.kasir.nama_lengkap},
         "metode": p.metode, "total": p.total, "bayar": p.bayar, "kembalian": p.hitung_kembalian()}
    if dengan_detail:
        d["detail"] = [{"id_produk": x.produk.id_produk, "kode_produk": x.produk.kode_produk,
                        "nama_produk": x.produk.nama_produk, "harga_satuan": x.harga_satuan,
                        "jumlah": x.jumlah, "subtotal": x.hitung_subtotal()} for x in t.daftar_detail]
    return d
