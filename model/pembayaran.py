"""ABSTRACTION + INHERITANCE + POLYMORPHISM.

Pembayaran (abstract)
   |- PembayaranTunai      : harus input uang, ada kembalian
   |- PembayaranNonTunai (abstract)
         |- PembayaranQris     : uang pas = total

Satu pemanggilan `p.is_cukup()` / `p.hitung_kembalian()` berperilaku beda
tergantung objek aslinya -> polymorphism.
"""
from abc import ABC, abstractmethod


class Pembayaran(ABC):
    METODE = ""
    LABEL = ""

    def __init__(self, total: int, bayar: int = 0):
        self.__total = int(total)
        self._bayar = int(bayar)

    @property
    def total(self): return self.__total

    @property
    def bayar(self): return self._bayar

    @property
    def metode(self): return self.METODE

    @abstractmethod
    def butuh_input_bayar(self) -> bool: ...

    @abstractmethod
    def is_cukup(self) -> bool: ...

    def hitung_kembalian(self) -> int:
        return max(self._bayar - self.__total, 0)


class PembayaranTunai(Pembayaran):
    METODE, LABEL = "TUNAI", "Tunai"

    def butuh_input_bayar(self): return True

    def is_cukup(self): return self._bayar >= self.total


class PembayaranNonTunai(Pembayaran, ABC):
    def __init__(self, total: int, bayar: int = 0):
        super().__init__(total, total)     # non-tunai selalu dibayar pas

    def butuh_input_bayar(self): return False

    def is_cukup(self): return True

    def hitung_kembalian(self): return 0


class PembayaranQris(PembayaranNonTunai):
    METODE, LABEL = "QRIS", "QRIS"


class PembayaranFactory:
    _kelas = {k.METODE: k for k in (PembayaranTunai, PembayaranQris)}

    @classmethod
    def buat(cls, metode: str, total: int, bayar: int = 0) -> Pembayaran:
        try:
            return cls._kelas[(metode or "").upper()](total, bayar)
        except KeyError:
            raise ValueError("Metode pembayaran tidak valid")

    @classmethod
    def daftar(cls):
        return [(k.METODE, k.LABEL) for k in cls._kelas.values()]
