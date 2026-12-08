from dao.base_dao import BaseDAO
from model.user import User, UserFactory


class UserDAO(BaseDAO[User]):
    TABEL, PK, URUTAN = "users", "id_user", "role, username"

    def _dari_row(self, r) -> User:
        return UserFactory.buat(r["role"], id_user=r["id_user"], username=r["username"],
                                nama_lengkap=r["nama_lengkap"], password_hash=r["password"],
                                status=r["status"])

    def cari_username(self, username):
        r = self._db.ambil_satu("select * from users where username=?", (username,))
        return self._dari_row(r) if r else None

    def login(self, username, password):
        u = self.cari_username((username or "").strip())
        return u if u and u.aktif and u.cek_password(password) else None

    def simpan(self, u: User) -> User:
        if u.id_user is None:
            cur = self._db.jalankan(
                "insert into users(username,password,nama_lengkap,role,status) values (?,?,?,?,?)",
                (u.username, u.password_hash, u.nama_lengkap, u.role, u.status))
            u.id_user = cur.lastrowid
        else:
            self._db.jalankan(
                "update users set username=?, password=?, nama_lengkap=?, role=?, status=? where id_user=?",
                (u.username, u.password_hash, u.nama_lengkap, u.role, u.status, u.id_user))
        return u
