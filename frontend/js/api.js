// Helper pemanggil API. JANGAN diubah kalau tidak perlu: semua halaman memakai fungsi ini.
// Cara pakai:   const produk = await api('GET', '/produk?cari=nasi');
//               await api('POST', '/transaksi', { items: [{id_produk: 1, jumlah: 2}], metode: 'TUNAI', bayar: 50000 });
// Jika server membalas error, fungsi ini melempar Error dengan pesan dari server (e.message).
async function api(method, path, body) {
  const res = await fetch('/api' + path, {
    method,
    credentials: 'same-origin',
    headers: { 'Content-Type': 'application/json' },
    body: method === 'GET' || method === 'DELETE' ? undefined : JSON.stringify(body || {}),
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) { const e = new Error(data.error || 'Terjadi kesalahan'); e.status = res.status; throw e; }
  return data;
}
const rupiah = n => 'Rp ' + Number(n || 0).toLocaleString('id-ID');
