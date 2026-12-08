from flask import request, session
from controller.base_controller import BaseController, PUBLIK, SEMUA


class AuthController(BaseController):
    def daftar_route(self):
        return [
            ("/", "auth.root", self.root, ["GET"], PUBLIK),
            ("/login", "auth.login", self.login, ["GET", "POST"], PUBLIK),
            ("/logout", "auth.logout", self.logout, ["GET"], PUBLIK),
        ]

    def root(self):
        return self.alihkan("dashboard.index")

    def login(self):
        if request.method == "POST":
            username = request.form.get("username", "")
            password = request.form.get("password", "")
            if not username.strip() or not password:
                self.pesan("Username dan password tidak boleh kosong", "error")
            else:
                user = self._user_dao.login(username, password)
                if user:
                    session.clear()
                    session["id_user"] = user.id_user
                    return self.alihkan("dashboard.index")
                self.pesan("Username/password salah atau akun nonaktif", "error")
        return self.tampil("login.html")

    def logout(self):
        session.clear()
        return self.alihkan("auth.login")
