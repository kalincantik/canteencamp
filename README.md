# Canteen Camp - Aplikasi Manajemen Kantin (Python OOP + HTML)

Kelompok 6 - INF 3C. Backend Python (Flask) dengan konsep OOP, UI HTML, database SQLite (`database/Kantin.db`).

## Menjalankan
```bash
pip install -r requirements.txt
python app.py          # buka http://127.0.0.1:5000
```
Akun (dari database): `admin / admin123` (Admin), `kasir1 / kasir123` dan `kasir2 / kasir123` (Kasir).
Database dimigrasi otomatis saat aplikasi pertama kali jalan.

## Dua cara memakai tampilan
| | Alamat | Isi |
|---|---|---|
| **UI HTML bawaan** | `http://127.0.0.1:5000/` | Halaman Jinja (`templates/`, `static/`) |
| **UI buatan sendiri** | `http://127.0.0.1:5000/ui/` | File di folder `frontend/` (plug and play) |

Frontend buatan sendiri cukup menaruh HTML/CSS/JS di `frontend/` dan memanggil API (`/api/...`)
lewat fungsi `api()` di `frontend/js/api.js`. Backend (controller, DAO, model) tidak perlu diubah.
Daftar endpoint ada di **`docs/API.md`**. Isi awal `frontend/` hanya contoh kecil (login, produk, keranjang, bayar).

## Hak akses
| Menu | Admin | Kasir |
|---|:-:|:-:|
| Dashboard, Transaksi Penjualan (keranjang, bayar, struk), Riwayat | ✔ | ✔ (hanya transaksi miliknya) |
| Produk (+pencarian), Kategori, Stok, Pengguna, Laporan | ✔ | ✘ |

## Pemetaan konsep OOP -> kode
| Konsep | Penerapan | File |
|---|---|---|
| **Abstraction** | `User` (abstract), `Pembayaran` (abstract), `BaseController` (abstract) | `model/user.py`, `model/pembayaran.py`, `controller/base_controller.py` |
| **Inheritance** | `Admin`, `Kasir` turunan `User`; `PembayaranTunai/Qris` turunan `Pembayaran`; semua controller turunan `BaseController` | `model/`, `controller/` |
| **Polymorphism** | `get_hak_akses()` / `menu_diizinkan()` beda di Admin & Kasir; `is_cukup()` / `hitung_kembalian()` beda di tiap metode bayar; `UserFactory`, `PembayaranFactory` | `model/user.py`, `model/pembayaran.py` |
| **Encapsulation** | atribut private (`__nama`) + `@property` getter/setter + validasi (harga >= 0, stok >= 0, jumlah >= 1, password di-hash) | `model/*.py` |
| **Interface** | `ICrud[T]` (kontrak DAO), `IDapatDicetak` (kontrak objek yang bisa dicetak, diimplementasi `Transaksi`) | `interface/` |
| **Generics** | `ICrud[T]`, `BaseDAO[T]` -> `ProdukDAO(BaseDAO[Produk])`, `UserDAO(BaseDAO[User])`, dst. Operasi `semua/cari_id/hapus` ditulis sekali | `interface/icrud.py`, `dao/base_dao.py` |
| **Singleton** | `KoneksiDB` hanya punya satu instance & satu koneksi | `config/koneksi.py` |
| **Service layer** | `StokService`, `PenjualanService`, `PenggunaService`: aturan bisnis ditulis sekali, dipakai controller HTML dan controller API | `service/` |
| **MVC + DAO** | Model = `model/`, View = `templates/`, Controller = `controller/`, DAO = `dao/` | semua |
| **Composition / Aggregation** | `Transaksi` memiliki `Pembayaran` + `DetailTransaksi`; `Keranjang` mengumpulkan `DetailTransaksi` | `model/transaksi.py`, `model/keranjang.py` |
| **Util** | `StrukWriter.cetak_ke_file()` menulis struk `.txt` ke folder `struk/` | `util/struk_writer.py` |

Alur request: `Browser (HTML) -> Controller (method) -> Service -> DAO (SQL via KoneksiDB) -> Model -> template HTML / JSON`

Tes otomatis (database sementara, data asli aman): `python -m unittest discover -s tests -t .`

## Alur transaksi
1. Kasir klik produk -> `Keranjang.tambah_item()` (validasi stok) -> disimpan di session.
2. Pilih metode + bayar -> `PembayaranFactory.buat()` -> `is_cukup()` (polymorphism).
3. `TransaksiDAO.simpan()` dalam **satu transaksi DB**: insert transaksi + detail, kurangi stok, catat `riwayat_stok` (KELUAR). Gagal satu = batal semua (rollback).
4. `StrukWriter` menulis `struk/TRX-YYYYMMDD-NNN.txt`, lalu halaman struk tampil.

## Catatan terhadap desain di PPT / DB
- **Metode bayar**: Tunai dan QRIS, sesuai constraint `metode_bayar` di `Kantin.db` (tidak ada perubahan skema).
- **Database**: PPT menyebut MySQL, project ini memakai SQLite sesuai `Kantin.db`. Kalau dosen minta MySQL, hanya `config/koneksi.py` + sedikit sintaks SQL yang perlu diganti (DAO lain tetap).
- **Class diagram**: `Pembayaran` dipecah jadi subclass per metode supaya polymorphism terlihat jelas (diagram awal hanya satu kelas `Pembayaran` dengan atribut `metode`). `PembayaranNonTunai` ditambahkan sebagai kelas abstrak perantara.
- Harga/total memakai integer (Rupiah) sesuai tipe `INTEGER` di `Kantin.db` (ERD menulis DECIMAL).
- Stok hanya berubah lewat penjualan (KELUAR) atau menu Stok (MASUK / PENYESUAIAN), semuanya tercatat di `riwayat_stok`.
- Sesuai batasan PPT: tidak ada ekspor laporan.
- **Password**: di `Kantin.db` awal password masih teks biasa. Saat pertama jalan, otomatis diubah menjadi hash (scrypt); password untuk login tetap sama.
- Data contoh (produk, kategori, 2 akun) hanya dibuat bila tabel `users` kosong. Database yang disertakan sudah berisi data milik kelompok, jadi tidak ada data contoh tambahan.
- Stok awal produk di `Kantin.db` belum punya baris di `riwayat_stok`; riwayat baru tercatat mulai dari perubahan stok pertama.
- Ingin memakai file database di lokasi lain: `KANTIN_DB=/path/Kantin.db python app.py`.
