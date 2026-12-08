"""INTERFACE: objek yang bisa dicetak ke file teks (dipakai StrukWriter)."""
from abc import ABC, abstractmethod


class IDapatDicetak(ABC):
    @abstractmethod
    def nama_berkas(self) -> str: ...

    @abstractmethod
    def ke_teks(self) -> str: ...
