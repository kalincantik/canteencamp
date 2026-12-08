"""Service: aturan pengelolaan pengguna (dipakai controller HTML dan API)."""
from dao.userDAO import UserDAO
from model.user import UserFactory


class PenggunaService:
    def __init__(self):
        self.dao = UserDAO()

    def simpan(self, pelaku, username, nama_lengkap, role, password, status, id_user=None):
        if id_user:
            lama = self.dao.cari_id(id_user)
            if lama is None:
                raise LookupError("Pengguna tidak ditemukan")
            if lama.id_user == pelaku.id_user and role != lama.role:
                raise ValueError("Anda tidak bisa mengubah role akun sendiri")
            u = UserFactory.buat(role, id_user=lama.id_user, password_hash=lama.password_hash)
        else:
            if not password:
                raise ValueError("Password wajib diisi untuk pengguna baru")
            u = UserFactory.buat(role)
        u.username = username
        u.nama_lengkap = nama_lengkap
        u.status = status
        if password:
            u.set_password(password)
        if id_user and id_user == pelaku.id_user and not u.aktif:
            raise ValueError("Anda tidak bisa menonaktifkan akun sendiri")
        return self.dao.simpan(u)          # IntegrityError bila username sudah dipakai

    def hapus(self, pelaku, id_user):
        if id_user == pelaku.id_user:
            raise ValueError("Anda tidak bisa menghapus akun sendiri")
        if not self.dao.hapus(id_user):    # DataTerpakaiError bila sudah punya transaksi
            raise LookupError("Pengguna tidak ditemukan")
