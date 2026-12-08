"""Menyiapkan database: buat tabel (jika belum ada), migrasi kecil, dan isi data contoh.

Dipanggil otomatis oleh KoneksiDB saat pertama kali koneksi dibuat.
Bisa juga dijalankan manual:  python database/init_db.py
"""
import os
import sqlite3
from datetime import datetime
from werkzeug.security import generate_password_hash

SCHEMA = os.path.join(os.path.dirname(__file__), "schema.sql")


def siapkan(conn: sqlite3.Connection) -> None:
    with open(SCHEMA, encoding="utf-8") as f:
        conn.executescript(f.read())
    _migrasi_password(conn)
    _isi_data_contoh(conn)


def _migrasi_password(conn):
    """Password lama yang masih teks biasa (mis. 'admin123') diubah menjadi hash.
    Password yang sudah berupa hash tidak disentuh, jadi aman dijalankan berulang."""
    for r in conn.execute("select id_user, password from users").fetchall():
        if not r[1].startswith(("scrypt:", "pbkdf2:")):
            conn.execute("update users set password=? where id_user=?",
                         (generate_password_hash(r[1]), r[0]))


def _isi_data_contoh(conn):
    if conn.execute("select count(*) from users").fetchone()[0] > 0:
        return
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn.execute("insert into users(username,password,nama_lengkap,role) values (?,?,?,?)",
                 ("admin", generate_password_hash("admin123"), "Admin Kantin", "ADMIN"))
    conn.execute("insert into users(username,password,nama_lengkap,role) values (?,?,?,?)",
                 ("kasir", generate_password_hash("kasir123"), "Budi", "KASIR"))
    for k in ("Makanan", "Minuman", "Snack"):
        conn.execute("insert into kategori(nama_kategori) values (?)", (k,))
    contoh = [("P001", "Nasi Goreng", 1, 15000, 24), ("P002", "Mie Goreng", 1, 13000, 18),
              ("P003", "Es Teh", 2, 5000, 40), ("P004", "Kopi Susu", 2, 10000, 30),
              ("P005", "Keripik", 3, 8000, 25)]
    for kode, nama, kat, harga, stok in contoh:
        cur = conn.execute(
            "insert into produk(kode_produk,nama_produk,id_kategori,harga,stok) values (?,?,?,?,?)",
            (kode, nama, kat, harga, stok))
        conn.execute(
            "insert into riwayat_stok(id_produk,id_user,jenis,jumlah,stok_sebelum,stok_sesudah,keterangan,tanggal)"
            " values (?,?,?,?,?,?,?,?)", (cur.lastrowid, 1, "MASUK", stok, 0, stok, "Stok awal (data contoh)", now))


if __name__ == "__main__":
    path = os.path.join(os.path.dirname(__file__), "Kantin.db")
    c = sqlite3.connect(path, isolation_level=None)
    c.execute("PRAGMA foreign_keys=ON")
    siapkan(c)
    print("Database siap:", path)
