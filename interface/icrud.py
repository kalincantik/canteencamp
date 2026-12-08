"""INTERFACE (kontrak) + GENERICS.

ICrud[T] adalah interface generik: setiap DAO wajib menyediakan 4 operasi dasar
untuk tipe data T (Produk, Kategori, User, ...).
"""
from abc import ABC, abstractmethod
from typing import Generic, List, Optional, TypeVar

T = TypeVar("T")


class ICrud(ABC, Generic[T]):
    @abstractmethod
    def semua(self) -> List[T]: ...

    @abstractmethod
    def cari_id(self, id_) -> Optional[T]: ...

    @abstractmethod
    def simpan(self, objek: T) -> T: ...

    @abstractmethod
    def hapus(self, id_) -> bool: ...
