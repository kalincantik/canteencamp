"""INHERITANCE + ABSTRACTION + POLYMORPHISM + ENCAPSULATION

User        : abstract class (tidak bisa di-instansiasi langsung)
Admin/Kasir : subclass, masing-masing meng-override getHakAkses() dan menuDiizinkan()
"""
from abc import ABC, abstractmethod
from werkzeug.security import check_password_hash


class User(ABC):
    def __init__(self, id_user=None, username="", nama_lengkap="", password_hash="", status=1):
        self.__id_user = id_user                  # atribut private (-) sesuai class diagram
        self.__username = username
        self.__nama_lengkap = nama_lengkap
        self.__password_hash = password_hash
        self.__status = int(status)

    # ---- getter / setter (encapsulation) ----
    @property
    def id_user(self): return self.__id_user

    @id_user.setter
    def id_user(self, v): self.__id_user = v

    @property
    def username(self): return self.__username

    @username.setter
    def username(self, v):
        v = (v or "").strip()
        if not v:
            raise ValueError("Username tidak boleh kosong")
        self.__username = v

    @property
    def nama_lengkap(self): return self.__nama_lengkap

    @nama_lengkap.setter
    def nama_lengkap(self, v):
        v = (v or "").strip()
        if not v:
            raise ValueError("Nama lengkap tidak boleh kosong")
        self.__nama_lengkap = v

    @property
    def password_hash(self): return self.__password_hash

    @property
    def status(self): return self.__status

    @status.setter
    def status(self, v): self.__status = 1 if int(v) else 0

    @property
    def aktif(self): return self.__status == 1

    def set_password(self, plain: str):
        from werkzeug.security import generate_password_hash
        if len(plain or "") < 4:
            raise ValueError("Password minimal 4 karakter")
        self.__password_hash = generate_password_hash(plain)

    def cek_password(self, plain: str) -> bool:
        return check_password_hash(self.__password_hash, plain or "")

    # ---- method abstrak: WAJIB di-override subclass (polymorphism) ----
    @property
    @abstractmethod
    def role(self) -> str: ...

    @abstractmethod
    def get_hak_akses(self) -> str: ...

    @abstractmethod
    def menu_diizinkan(self) -> list: ...
    
    @abstractmethod
    def lingkup_transaksi(self):
        """None = boleh melihat SEMUA transaksi; angka = hanya transaksi milik id_user itu."""

    @abstractmethod
    def boleh_akses_transaksi(self, transaksi) -> bool:
        """Apakah user ini boleh membuka transaksi tersebut (struk/detail)?"""


class Admin(User):
    @property
    def role(self): return "ADMIN"

    def get_hak_akses(self):
        return "Admin: dapat mengakses semua menu"

    def menu_diizinkan(self):
        return ["dashboard", "penjualan", "riwayat", "produk", "kategori",
                "stok", "laporan", "pengguna"]
    
    def lingkup_transaksi(self):
        return None                         # Admin melihat semua transaksi

    def boleh_akses_transaksi(self, transaksi):
        return True 


class Kasir(User):
    @property
    def role(self): return "KASIR"

    def get_hak_akses(self):
        return "Kasir: keranjang, transaksi, pembayaran, struk, dan riwayat"

    def menu_diizinkan(self):
        return ["dashboard", "penjualan", "riwayat"]
    
    def lingkup_transaksi(self):
        return self.id_user                 # Kasir hanya melihat transaksinya sendiri

    def boleh_akses_transaksi(self, transaksi):
        return transaksi.kasir.id_user == self.id_user


class UserFactory:
    """Membuat objek Admin / Kasir sesuai nilai kolom `role` di database."""
    _kelas = {"ADMIN": Admin, "KASIR": Kasir}

    @classmethod
    def buat(cls, role, **kw) -> User:
        try:
            return cls._kelas[role.upper()](**kw)
        except KeyError:
            raise ValueError(f"Role tidak dikenal: {role}")