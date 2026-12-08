"""Dasar semua controller API (JSON). Turunan BaseController -> inheritance.

Perbedaan dengan controller HTML: kesalahan dikembalikan sebagai JSON
{"error": "pesan"} dengan kode HTTP yang sesuai (400/401/403/404/409/415), bukan redirect.
"""
import sqlite3
from functools import wraps

from flask import jsonify, request

from controller.base_controller import BaseController, PUBLIK
from dao.errors import DataTerpakaiError, StokTidakCukupError


class ApiError(Exception):
    def __init__(self, pesan, status=400):
        super().__init__(pesan)
        self.pesan, self.status = pesan, status


def bulat(data, kunci, label, minimum=0, wajib=True):
    """Ambil angka bulat dari body JSON, validasi tipe dan batas minimum."""
    v = data.get(kunci)
    if v is None or v == "":
        if wajib:
            raise ApiError(f"{label} wajib diisi")
        return None
    if isinstance(v, bool):
        raise ApiError(f"{label} harus berupa angka")
    try:
        f = float(v)
    except (TypeError, ValueError):
        raise ApiError(f"{label} harus berupa angka")
    if f != int(f):
        raise ApiError(f"{label} harus bilangan bulat")
    if int(f) < minimum:
        raise ApiError(f"{label} minimal {minimum}")
    return int(f)


class BaseApiController(BaseController):
    def _lindungi(self, handler, roles):
        @wraps(handler)
        def wrapper(*a, **kw):
            try:
                # Perlindungan CSRF: request tulis wajib berformat JSON (form lintas-situs tidak bisa)
                if request.method in ("POST", "PUT") and not request.is_json:
                    raise ApiError("Content-Type harus application/json", 415)
                if roles is not PUBLIK:
                    user = self.pengguna_sekarang()
                    if user is None:
                        raise ApiError("Silakan login terlebih dahulu", 401)
                    if user.role not in roles:
                        raise ApiError("Anda tidak memiliki akses ke fitur ini", 403)
                hasil = handler(*a, **kw)
                if isinstance(hasil, tuple):
                    return jsonify(hasil[0]), hasil[1]
                return hasil if hasattr(hasil, "status_code") else jsonify(hasil)
            except ApiError as e:
                return jsonify({"error": e.pesan}), e.status
            except LookupError as e:
                return jsonify({"error": str(e).strip("'\"") or "Data tidak ditemukan"}), 404
            except ValueError as e:
                return jsonify({"error": str(e) or "Input tidak valid"}), 400
            except (DataTerpakaiError, StokTidakCukupError) as e:
                return jsonify({"error": str(e)}), 409
            except sqlite3.IntegrityError:
                return jsonify({"error": "Data duplikat atau tidak valid (kode/username sudah dipakai)"}), 409
        return wrapper

    @staticmethod
    def body() -> dict:
        data = request.get_json(silent=True)
        return data if isinstance(data, dict) else {}
