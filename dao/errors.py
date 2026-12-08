class DataTerpakaiError(Exception):
    """Data tidak bisa dihapus karena masih dipakai tabel lain (foreign key)."""


class StokTidakCukupError(Exception):
    """Stok produk tidak mencukupi saat transaksi."""
