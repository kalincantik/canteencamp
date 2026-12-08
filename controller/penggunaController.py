import sqlite3
from flask import request
from controller.base_controller import BaseController, ADMIN
from dao.errors import DataTerpakaiError
from service.pengguna_service import PenggunaService


class PenggunaController(BaseController):
    def __init__(self):
        super().__init__()
        self.service = PenggunaService()

    def daftar_route(self):
        return [
            ("/pengguna", "pengguna.index", self.index, ["GET"], ADMIN),
            ("/pengguna/simpan", "pengguna.simpan", self.simpan, ["POST"], ADMIN),
            ("/pengguna/hapus", "pengguna.hapus", self.hapus, ["POST"], ADMIN),
        ]

    def index(self):
        return self.tampil("pengguna.html", data=self._user_dao.semua())

    def simpan(self):
        f = request.form
        try:
            self.service.simpan(self.pengguna_sekarang(), f.get("username"), f.get("nama_lengkap"),
                                f.get("role", "KASIR"), f.get("password"), 1 if f.get("status") else 0,
                                int(f["id_user"]) if f.get("id_user") else None)
            self.pesan("Pengguna disimpan")
        except sqlite3.IntegrityError:
            self.pesan("Username sudah dipakai", "error")
        except (ValueError, LookupError) as e:
            self.pesan(str(e), "error")
        return self.alihkan("pengguna.index")

    def hapus(self):
        try:
            self.service.hapus(self.pengguna_sekarang(), int(request.form.get("id_user", 0)))
            self.pesan("Pengguna dihapus")
        except DataTerpakaiError:
            self.pesan("Pengguna sudah punya transaksi/riwayat. Nonaktifkan saja (hilangkan centang Aktif).", "error")
        except (ValueError, LookupError) as e:
            self.pesan(str(e), "error")
        return self.alihkan("pengguna.index")
