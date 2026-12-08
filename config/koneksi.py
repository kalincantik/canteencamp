"""KoneksiDB - Singleton Pattern.

Hanya ada SATU objek KoneksiDB (dan satu koneksi SQLite) selama aplikasi berjalan.
`KoneksiDB()` dipanggil berkali-kali pun selalu mengembalikan objek yang sama.
"""
import os
import sqlite3
import threading
from contextlib import contextmanager

from database import init_db

DB_PATH = os.environ.get(
    "KANTIN_DB",
    os.path.join(os.path.dirname(os.path.dirname(__file__)), "database", "Kantin.db"))


class KoneksiDB:
    __instance = None          # satu-satunya instance (private)

    def __new__(cls):
        if cls.__instance is None:
            obj = super().__new__(cls)
            obj.__lock = threading.RLock()
            obj.__conn = sqlite3.connect(DB_PATH, check_same_thread=False,
                                         isolation_level=None, timeout=5)
            obj.__conn.row_factory = sqlite3.Row
            obj.__conn.execute("PRAGMA foreign_keys=ON")
            init_db.siapkan(obj.__conn)
            cls.__instance = obj
        return cls.__instance

    # ---- helper query (thread-safe) ----
    def ambil_semua(self, sql, params=()):
        with self.__lock:
            return self.__conn.execute(sql, params).fetchall()

    def ambil_satu(self, sql, params=()):
        with self.__lock:
            return self.__conn.execute(sql, params).fetchone()

    def jalankan(self, sql, params=()):
        with self.__lock:
            return self.__conn.execute(sql, params)

    @contextmanager
    def transaksi(self):
        """BEGIN ... COMMIT; kalau ada error -> ROLLBACK (semua perubahan dibatalkan)."""
        with self.__lock:
            self.__conn.execute("BEGIN")
            try:
                yield self
                self.__conn.execute("COMMIT")
            except BaseException:
                self.__conn.execute("ROLLBACK")
                raise
