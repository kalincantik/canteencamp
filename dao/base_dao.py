"""GENERICS: BaseDAO[T] - kerangka DAO untuk tipe data apa pun.

Operasi umum (semua, cari_id, hapus) ditulis SEKALI di sini; DAO turunan hanya
mengisi bagian yang spesifik (_dari_row dan simpan).
"""
import sqlite3
from abc import abstractmethod
from typing import Generic, List, Optional

from config.koneksi import KoneksiDB
from dao.errors import DataTerpakaiError
from interface.icrud import ICrud, T


class BaseDAO(ICrud[T], Generic[T]):
    TABEL = ""
    PK = ""
    URUTAN = ""

    def __init__(self):
        self._db = KoneksiDB()           # Singleton: selalu objek yang sama

    @abstractmethod
    def _dari_row(self, row) -> T: ...

    def semua(self) -> List[T]:
        sql = f"select * from {self.TABEL}" + (f" order by {self.URUTAN}" if self.URUTAN else "")
        return [self._dari_row(r) for r in self._db.ambil_semua(sql)]

    def cari_id(self, id_) -> Optional[T]:
        r = self._db.ambil_satu(f"select * from {self.TABEL} where {self.PK}=?", (id_,))
        return self._dari_row(r) if r else None

    def hapus(self, id_) -> bool:
        try:
            cur = self._db.jalankan(f"delete from {self.TABEL} where {self.PK}=?", (id_,))
            return cur.rowcount > 0
        except sqlite3.IntegrityError:
            raise DataTerpakaiError("Data masih dipakai oleh data lain")
