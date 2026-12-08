# Dokumentasi API Canteen Camp

Dipakai oleh frontend buatan sendiri di folder `frontend/` (dibuka lewat `http://127.0.0.1:5000/ui/`).
Semua jawaban berformat JSON. Kalau gagal: `{"error": "pesan"}` dengan kode HTTP 400/401/403/404/409/415.

## Cara pakai dari JavaScript
`frontend/js/api.js` sudah menyediakan fungsi siap pakai:

```js
const produk = await api('GET', '/produk?cari=nasi');
const hasil  = await api('POST', '/transaksi', { items: [{id_produk: 1, jumlah: 2}], metode: 'TUNAI', bayar: 50000 });
try { await api('POST', '/login', {username, password}); } catch (e) { alert(e.message); }   // pesan error dari server
```

Aturan penting:
- HTML **harus dibuka lewat server Flask** (`/ui/`), bukan klik dobel file `.html`, supaya cookie login terkirim.
- Request `POST`/`PUT` wajib `Content-Type: application/json` (sudah diurus `api()`).
- Uang berupa bilangan bulat Rupiah. Tanggal `YYYY-MM-DD`.
- Keranjang disimpan di JavaScript, lalu dikirim sekaligus saat `POST /api/transaksi`.

## Endpoint
| Method | Alamat | Akses | Keterangan |
|---|---|---|---|
| POST | `/api/login` | publik | body `{username, password}` -> data user + `menu` |
| POST | `/api/logout` | - | body `{}` |
| GET | `/api/me` | login | data user, `role`, `menu` (daftar menu yang boleh) |
| GET | `/api/dashboard` | login | `hari_ini{omzet,jumlah}`, `total_produk`, `jumlah_stok_menipis`, `transaksi_terbaru`, `stok_menipis` (kasir: hanya miliknya) |
| GET | `/api/kategori` | login | + `jumlah_produk` |
| POST / PUT / DELETE | `/api/kategori[/id]` | Admin | `{nama_kategori}` |
| GET | `/api/produk?cari=&kategori=&tersedia=1` | login | cari nama/kode |
| GET | `/api/produk/<id>` | login | |
| POST | `/api/produk` | Admin | `{kode_produk, nama_produk, id_kategori, harga, stok}` (stok = stok awal, tercatat di riwayat) |
| PUT | `/api/produk/<id>` | Admin | `{kode_produk, nama_produk, id_kategori, harga}`. **Stok tidak berubah di sini.** |
| DELETE | `/api/produk/<id>` | Admin | 409 bila sudah punya transaksi/riwayat |
| POST | `/api/stok` | Admin | MASUK: `{id_produk, jenis:"MASUK", jumlah, keterangan}`; PENYESUAIAN: `{id_produk, jenis:"PENYESUAIAN", stok_baru, keterangan}` |
| GET | `/api/stok/riwayat?id_produk=&limit=` | Admin | |
| POST | `/api/transaksi` | login | `{items:[{id_produk,jumlah}], metode:"TUNAI"\|"QRIS", bayar}` -> transaksi + `detail` + `struk` (teks). `bayar` hanya untuk TUNAI. |
| GET | `/api/transaksi` | login | Admin: semua, Kasir: miliknya |
| GET | `/api/transaksi/<kode>` | login | beserta `detail` |
| GET | `/api/transaksi/<kode>/struk` | login | unduh `.txt` |
| GET | `/api/laporan?dari=&sampai=` | Admin | `ringkasan{omzet,jumlah,rata2}`, `produk_terlaris`, `per_metode` |
| GET/POST | `/api/pengguna` | Admin | `{username, nama_lengkap, role:"ADMIN"\|"KASIR", password, status}` |
| PUT/DELETE | `/api/pengguna/<id>` | Admin | PUT boleh sebagian field (yang tidak dikirim tetap) |

## Daftar menu (`menu` di `/api/me`)
`dashboard, penjualan, riwayat, produk, kategori, stok, laporan, pengguna`.
Admin mendapat semuanya, Kasir hanya `dashboard, penjualan, riwayat`. Tampilkan menu sesuai daftar ini.

## Bentuk data
```json
produk    {"id_produk":1,"kode_produk":"P001","nama_produk":"Nasi Goreng","harga":15000,"stok":24,"stok_menipis":false,
           "kategori":{"id_kategori":1,"nama_kategori":"Makanan"}}
transaksi {"id_transaksi":1,"kode_transaksi":"TRX-20261205-001","tanggal":"2026-12-05 10:30:00",
           "kasir":{"id_user":2,"nama_lengkap":"Budi"},"metode":"TUNAI","total":30000,"bayar":50000,"kembalian":20000,
           "detail":[{"id_produk":1,"nama_produk":"Nasi Goreng","harga_satuan":15000,"jumlah":2,"subtotal":30000}]}
```
