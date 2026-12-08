import os
import unittest
from datetime import date

from app import buat_app

app = buat_app()


def klien(user=None, pw=None):
    c = app.test_client()
    if user:
        r = c.post("/api/login", json={"username": user, "password": pw})
        assert r.status_code == 200, r.get_json()
    return c


class TestAkses(unittest.TestCase):
    def test_login(self):
        self.assertEqual(klien().post("/api/login", json={"username": "admin", "password": "x"}).status_code, 401)
        r = klien().post("/api/login", json={"username": "admin", "password": "admin123"})
        self.assertEqual(r.status_code, 200)
        self.assertIn("laporan", r.get_json()["menu"])
        self.assertNotIn("password", r.get_json())

    def test_menu_kasir_terbatas(self):
        self.assertEqual(klien("kasir", "kasir123").get("/api/me").get_json()["menu"],
                         ["dashboard", "penjualan", "riwayat"])

    def test_tanpa_login_401(self):
        self.assertEqual(klien().get("/api/produk").status_code, 401)

    def test_kasir_dilarang_403(self):
        k = klien("kasir", "kasir123")
        self.assertEqual(k.get("/api/laporan").status_code, 403)
        self.assertEqual(k.get("/api/pengguna").status_code, 403)
        self.assertEqual(k.post("/api/produk", json={}).status_code, 403)

    def test_post_bukan_json_ditolak(self):
        self.assertEqual(klien().post("/api/login", data={"username": "admin", "password": "admin123"}).status_code, 415)

    def test_api_tidak_ada_json_404(self):
        r = klien("admin", "admin123").get("/api/tidak-ada")
        self.assertEqual(r.status_code, 404)
        self.assertIn("error", r.get_json())

    def test_folder_frontend_dilayani(self):
        c = klien()
        r = c.get("/ui/")
        self.assertEqual(r.status_code, 200)
        self.assertIn(b"Canteen Camp", r.data)
        r.close()
        r = c.get("/ui/js/api.js")
        self.assertEqual(r.status_code, 200)
        r.close()


class TestMaster(unittest.TestCase):
    def setUp(self):
        self.a = klien("admin", "admin123")

    def test_produk_crud_dan_stok_awal(self):
        r = self.a.post("/api/produk", json={"kode_produk": "tst1", "nama_produk": "Roti Uji", "id_kategori": 3,
                                              "harga": 6000, "stok": 9})
        self.assertEqual(r.status_code, 201)
        p = r.get_json()
        self.assertEqual((p["kode_produk"], p["stok"]), ("TST1", 9))
        riw = self.a.get(f"/api/stok/riwayat?id_produk={p['id_produk']}").get_json()
        self.assertEqual(riw[0]["keterangan"], "Stok awal produk baru")
        # kode duplikat
        self.assertEqual(self.a.post("/api/produk", json={"kode_produk": "TST1", "nama_produk": "X", "id_kategori": 3,
                                                           "harga": 1}).status_code, 409)
        # PUT tidak boleh mengubah stok
        r = self.a.put(f"/api/produk/{p['id_produk']}", json={"kode_produk": "TST1", "nama_produk": "Roti Baru",
                                                                "id_kategori": 3, "harga": 7000, "stok": 999})
        self.assertEqual((r.get_json()["nama_produk"], r.get_json()["harga"], r.get_json()["stok"]),
                         ("Roti Baru", 7000, 9))
        # pencarian nama & kode
        self.assertEqual(len(self.a.get("/api/produk?cari=roti baru").get_json()), 1)
        self.assertEqual(len(self.a.get("/api/produk?cari=tst1").get_json()), 1)
        # produk yang punya riwayat stok tidak bisa dihapus
        self.assertEqual(self.a.delete(f"/api/produk/{p['id_produk']}").status_code, 409)

    def test_validasi_input(self):
        r = self.a.post("/api/produk", json={"kode_produk": "NEG", "nama_produk": "Neg", "id_kategori": 1, "harga": -5})
        self.assertEqual(r.status_code, 400)
        r = self.a.post("/api/produk", json={"kode_produk": "NEG", "nama_produk": "Neg", "id_kategori": 1, "harga": "abc"})
        self.assertEqual(r.status_code, 400)

    def test_kategori(self):
        r = self.a.post("/api/kategori", json={"nama_kategori": "Kategori Uji"})
        self.assertEqual(r.status_code, 201)
        idk = r.get_json()["id_kategori"]
        self.assertEqual(self.a.post("/api/kategori", json={"nama_kategori": "Kategori Uji"}).status_code, 409)
        self.assertEqual(self.a.delete(f"/api/kategori/{idk}").status_code, 200)
        self.assertEqual(self.a.delete("/api/kategori/1").status_code, 409)     # dipakai produk

    def test_pengguna(self):
        r = self.a.post("/api/pengguna", json={"username": "uji1", "nama_lengkap": "Uji Satu", "role": "KASIR",
                                                "password": "abcd"})
        self.assertEqual(r.status_code, 201)
        uid = r.get_json()["id_user"]
        self.assertEqual(self.a.post("/api/pengguna", json={"username": "uji1", "nama_lengkap": "Dup", "role": "KASIR",
                                                             "password": "abcd"}).status_code, 409)
        self.assertEqual(klien("uji1", "abcd").get("/api/me").status_code, 200)
        self.assertEqual(self.a.put(f"/api/pengguna/{uid}", json={"status": 0}).status_code, 200)
        self.assertEqual(klien().post("/api/login", json={"username": "uji1", "password": "abcd"}).status_code, 401)
        self.assertEqual(self.a.delete(f"/api/pengguna/{uid}").status_code, 200)
        me = self.a.get("/api/me").get_json()["id_user"]
        self.assertEqual(self.a.delete(f"/api/pengguna/{me}").status_code, 400)  # tidak bisa hapus diri sendiri


class TestStokTransaksi(unittest.TestCase):
    def setUp(self):
        self.a = klien("admin", "admin123")
        self.k = klien("kasir", "kasir123")

    def stok(self, idp):
        return self.a.get(f"/api/produk/{idp}").get_json()["stok"]

    def test_stok_masuk_dan_penyesuaian(self):
        s0 = self.stok(5)
        self.assertEqual(self.a.post("/api/stok", json={"id_produk": 5, "jenis": "MASUK", "jumlah": 4}).status_code, 200)
        self.assertEqual(self.stok(5), s0 + 4)
        r = self.a.post("/api/stok", json={"id_produk": 5, "jenis": "PENYESUAIAN", "stok_baru": 11, "keterangan": "opname"})
        self.assertEqual((r.get_json()["stok_lama"], r.get_json()["stok_baru"]), (s0 + 4, 11))
        self.assertEqual(self.a.post("/api/stok", json={"id_produk": 5, "jenis": "KELUAR", "jumlah": 1}).status_code, 400)
        self.assertEqual(self.a.post("/api/stok", json={"id_produk": 5, "jenis": "MASUK", "jumlah": 0}).status_code, 400)

    def test_tunai_qris_dan_stok_berkurang(self):
        s0 = self.stok(1)
        r = self.k.post("/api/transaksi", json={"items": [{"id_produk": 1, "jumlah": 2}], "metode": "TUNAI", "bayar": 50000})
        self.assertEqual(r.status_code, 201)
        t = r.get_json()
        self.assertEqual((t["total"], t["kembalian"]), (30000, 20000))
        self.assertIn("KEMBALI", t["struk"])
        self.assertTrue(os.path.exists(os.path.join(os.environ["KANTIN_STRUK"], t["kode_transaksi"] + ".txt")))
        self.assertEqual(self.stok(1), s0 - 2)
        # riwayat KELUAR tercatat
        jenis = [h["jenis"] for h in self.a.get("/api/stok/riwayat?id_produk=1").get_json()]
        self.assertEqual(jenis[0], "KELUAR")
        # QRIS: bayar pas
        r = self.k.post("/api/transaksi", json={"items": [{"id_produk": 4, "jumlah": 1}], "metode": "QRIS"})
        self.assertEqual((r.status_code, r.get_json()["kembalian"], r.get_json()["bayar"]), (201, 0, 10000))

    def test_transaksi_ditolak(self):
        s0 = self.stok(2)
        kirim = lambda **kw: self.k.post("/api/transaksi", json=kw)
        self.assertEqual(kirim(items=[{"id_produk": 2, "jumlah": 1}], metode="TUNAI", bayar=1).status_code, 400)   # kurang
        self.assertEqual(kirim(items=[{"id_produk": 2, "jumlah": 99999}], metode="QRIS").status_code, 400)          # lebih stok
        self.assertEqual(kirim(items=[{"id_produk": 2, "jumlah": 1}], metode="TRANSFER").status_code, 400)          # metode tak ada
        self.assertEqual(kirim(items=[], metode="TUNAI", bayar=1).status_code, 400)                                  # kosong
        self.assertEqual(kirim(items=[{"id_produk": 9999, "jumlah": 1}], metode="QRIS").status_code, 404)          # produk tak ada
        self.assertEqual(self.stok(2), s0)                                                                           # stok utuh

    def test_hak_akses_transaksi(self):
        kode = self.k.post("/api/transaksi", json={"items": [{"id_produk": 3, "jumlah": 1}], "metode": "QRIS"}).get_json()["kode_transaksi"]
        self.assertEqual(self.k.get(f"/api/transaksi/{kode}").status_code, 200)
        self.assertEqual(self.a.get(f"/api/transaksi/{kode}").status_code, 200)       # admin boleh semua
        self.assertEqual(self.k.get(f"/api/transaksi/{kode}/struk").mimetype, "text/plain")
        self.a.post("/api/pengguna", json={"username": "kasir9", "nama_lengkap": "Kasir Sembilan", "role": "KASIR", "password": "abcd"})
        self.assertEqual(klien("kasir9", "abcd").get(f"/api/transaksi/{kode}").status_code, 403)  # kasir lain dilarang
        self.assertEqual(klien("kasir9", "abcd").get("/api/transaksi").get_json(), [])
        # pengguna yang sudah punya transaksi tidak bisa dihapus
        uid = [u for u in self.a.get("/api/pengguna").get_json() if u["username"] == "kasir"][0]["id_user"]
        self.assertEqual(self.a.delete(f"/api/pengguna/{uid}").status_code, 409)

    def test_dashboard_dan_laporan(self):
        self.k.post("/api/transaksi", json={"items": [{"id_produk": 3, "jumlah": 1}], "metode": "QRIS"})
        d = self.k.get("/api/dashboard").get_json()
        self.assertGreaterEqual(d["hari_ini"]["jumlah"], 1)
        self.assertIn("stok_menipis", d)
        l = self.a.get(f"/api/laporan?dari={date.today().isoformat()}&sampai={date.today().isoformat()}").get_json()
        self.assertEqual(l["ringkasan"]["omzet"], sum(m["omzet"] for m in l["per_metode"]))
        self.assertTrue(l["produk_terlaris"])


if __name__ == "__main__":
    unittest.main()
