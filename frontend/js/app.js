// Logika halaman contoh. Keranjang disimpan di browser (variabel `cart`) lalu dikirim sekaligus saat bayar.
let cart = [];          // [{id_produk, nama, harga, jumlah, stok}]
let produkSekarang = [];

const $ = id => document.getElementById(id);
function pesan(teks) { const el = $('pesan'); el.textContent = teks || ''; el.classList.toggle('hidden', !teks); }
async function aman(fn) { try { pesan(''); return await fn(); } catch (e) { pesan(e.message); } }

async function mulai() {
  try {
    const me = await api('GET', '/me');                      // sudah login?
    $('siapa').textContent = ' · ' + me.nama_lengkap + ' (' + me.role + ')';
    $('login').classList.add('hidden'); $('kasir').classList.remove('hidden');
    muatProduk(); gambarKeranjang();
  } catch (e) { $('login').classList.remove('hidden'); $('kasir').classList.add('hidden'); }
}

async function masuk() {
  await aman(async () => { await api('POST', '/login', { username: $('u').value, password: $('p').value }); mulai(); });
}
async function keluar() { await api('POST', '/logout'); cart = []; $('siapa').textContent = ''; mulai(); }

async function muatProduk() {
  await aman(async () => {
    produkSekarang = await api('GET', '/produk?cari=' + encodeURIComponent($('cari').value.trim()));
    $('daftarProduk').innerHTML = produkSekarang.map(p =>
      `<button class="produk" ${p.stok < 1 ? 'disabled' : ''} onclick="tambah(${p.id_produk})">
         <b>${p.nama_produk}</b><br>${rupiah(p.harga)}<br><small>stok ${p.stok}</small></button>`).join('') || '<p>Tidak ada produk.</p>';
  });
}

function tambah(id) {
  const p = produkSekarang.find(x => x.id_produk === id);
  const ada = cart.find(x => x.id_produk === id);
  if (ada) { if (ada.jumlah < p.stok) ada.jumlah++; else pesan('Stok ' + p.nama_produk + ' tidak cukup'); }
  else cart.push({ id_produk: id, nama: p.nama_produk, harga: p.harga, jumlah: 1 });
  gambarKeranjang();
}

function gambarKeranjang() {
  $('keranjang').innerHTML = cart.map((c, i) =>
    `<div>${c.nama} x${c.jumlah} = ${rupiah(c.harga * c.jumlah)} <button class="ghost" onclick="cart.splice(${i},1);gambarKeranjang()">×</button></div>`).join('') || '<small>Keranjang kosong</small>';
  $('total').textContent = rupiah(cart.reduce((t, c) => t + c.harga * c.jumlah, 0));
  aturBayar();
}
function aturBayar() { $('bayar').classList.toggle('hidden', $('metode').value !== 'TUNAI'); }

async function bayar() {
  await aman(async () => {
    const hasil = await api('POST', '/transaksi', {
      items: cart.map(c => ({ id_produk: c.id_produk, jumlah: c.jumlah })),
      metode: $('metode').value, bayar: Number($('bayar').value || 0) });
    $('struk').textContent = hasil.struk; $('struk').classList.remove('hidden');
    cart = []; $('bayar').value = ''; gambarKeranjang(); muatProduk();
  });
}
mulai();
