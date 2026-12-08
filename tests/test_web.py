"""Regresi UI HTML (Jinja): memastikan refactor ke layer service tidak mengubah perilaku."""
import os
import unittest

from app import buat_app

app = buat_app()


def masuk(u, p):
    c = app.test_client()
    c.post("/login", data={"username": u, "password": p})
    return c


class TestWeb(unittest.TestCase):
    def test_halaman_admin(self):
        a = masuk("admin", "admin123")
        for p in ["/dashboard", "/produk", "/kategori", "/stok", "/pengguna", "/penjualan", "/riwayat", "/laporan"]:
            self.assertEqual(a.get(p).status_code, 200, p)

    def test_kasir_dibatasi(self):
        k = masuk("kasir", "kasir123")
        self.assertEqual(k.get("/penjualan").status_code, 200)
        for p in ["/produk", "/laporan", "/pengguna", "/stok", "/kategori"]:
            self.assertEqual(k.get(p).status_code, 302, p)

    def test_alur_penjualan(self):
        k = masuk("kasir", "kasir123")
        k.post("/penjualan/tambah", data={"id_produk": "1"})
        k.post("/penjualan/tambah", data={"id_produk": "3", "jumlah": "2"})
        self.assertIn("Rp 25.000", k.get("/penjualan").get_data(as_text=True))
        r = k.post("/penjualan/bayar", data={"metode": "TUNAI", "bayar": "10"})
        self.assertIn("kurang", k.get("/penjualan").get_data(as_text=True))
        r = k.post("/penjualan/bayar", data={"metode": "TUNAI", "bayar": "30000"})
        kode = r.headers["Location"].rsplit("/", 1)[1]
        struk = k.get(f"/struk/{kode}").get_data(as_text=True)
        self.assertIn("KEMBALI", struk)
        self.assertTrue(os.path.exists(os.path.join(os.environ["KANTIN_STRUK"], kode + ".txt")))

    def test_produk_dan_stok_form(self):
        a = masuk("admin", "admin123")
        a.post("/produk/simpan", data={"kode_produk": "web1", "nama_produk": "Produk Web", "id_kategori": "1", "harga": "4000", "stok": "6"})
        self.assertIn("Produk Web", a.get("/produk?q=web1").get_data(as_text=True))
        a.post("/stok/ubah", data={"id_produk": "5", "jenis": "MASUK", "jumlah": "3", "keterangan": "uji web"})
        self.assertIn("uji web", a.get("/stok").get_data(as_text=True))
        a.post("/produk/hapus", data={"id_produk": "1"})
        self.assertIn("tidak bisa dihapus", a.get("/produk").get_data(as_text=True))


if __name__ == "__main__":
    unittest.main()
