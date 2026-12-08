"""ABSTRACTION + INHERITANCE: kerangka semua controller.

Setiap controller adalah SUBCLASS dari BaseController dan wajib meng-override
daftar_route(). Aksi tombol di halaman HTML (form/link) dipetakan ke METHOD
controller ini (event handling berbasis OOP).
"""
from abc import ABC, abstractmethod
from functools import wraps

from flask import flash, redirect, render_template, session, url_for

from dao.userDAO import UserDAO

PUBLIK = None
SEMUA = ("ADMIN", "KASIR")
ADMIN = ("ADMIN",)


class BaseController(ABC):
    def __init__(self):
        self._user_dao = UserDAO()

    @abstractmethod
    def daftar_route(self) -> list:
        """List of (rule, endpoint, handler, methods, roles)."""

    def register(self, app):
        for rule, endpoint, handler, methods, roles in self.daftar_route():
            app.add_url_rule(rule, endpoint, self._lindungi(handler, roles), methods=methods)

    # ---------- hak akses ----------
    def _lindungi(self, handler, roles):
        @wraps(handler)
        def wrapper(*a, **kw):
            if roles is not PUBLIK:
                user = self.pengguna_sekarang()
                if user is None:
                    session.clear()
                    return redirect(url_for("auth.login"))
                if user.role not in roles:
                    flash("Anda tidak memiliki akses ke menu tersebut", "error")
                    return redirect(url_for("dashboard.index"))
            return handler(*a, **kw)
        return wrapper

    def pengguna_sekarang(self):
        uid = session.get("id_user")
        if uid is None:
            return None
        u = self._user_dao.cari_id(uid)
        return u if u and u.aktif else None

    # ---------- helper ----------
    def tampil(self, template, **ctx):
        return render_template(template, **ctx)

    def pesan(self, teks, kategori="success"):
        flash(teks, kategori)

    def alihkan(self, endpoint, **kw):
        return redirect(url_for(endpoint, **kw))
