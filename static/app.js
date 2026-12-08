// ---- Edit baris: isi form di atas dengan data baris (event handling sisi browser) ----
document.querySelectorAll(".js-edit").forEach(function (btn) {
  btn.addEventListener("click", function () {
    var form = document.querySelector("form.crud");
    var data = JSON.parse(btn.dataset.fill);
    Object.keys(data).forEach(function (k) {
      var el = form.elements[k];
      if (!el) return;
      if (el.type === "checkbox") el.checked = !!data[k]; else el.value = data[k];
    });
    var t = form.querySelector(".form-title");
    if (t) t.textContent = t.dataset.edit;
    var stok = form.elements["stok"];
    if (stok) stok.readOnly = true;           // stok produk diubah lewat menu Stok
    form.scrollIntoView({behavior: "smooth", block: "start"});
  });
});

// ---- Konfirmasi hapus ----
document.querySelectorAll("form[data-confirm]").forEach(function (f) {
  f.addEventListener("submit", function (e) { if (!confirm(f.dataset.confirm)) e.preventDefault(); });
});

// ---- Halaman stok: label berubah sesuai jenis ----
var jenis = document.getElementById("jenis-stok");
if (jenis) jenis.addEventListener("change", function () {
  document.getElementById("label-jumlah").textContent =
    jenis.value === "MASUK" ? "Jumlah masuk" : "Stok sebenarnya";
});

// ---- Kasir: metode bayar & kembalian ----
var metode = document.getElementById("metode");
if (metode) {
  var total = parseInt(document.getElementById("total").dataset.total, 10) || 0;
  var bayar = document.getElementById("bayar");
  var grup = document.getElementById("grup-bayar");
  var info = document.getElementById("info-nontunai");
  var kemb = document.getElementById("kembalian");
  var btn = document.getElementById("btn-bayar");
  var rp = function (n) { return "Rp " + n.toString().replace(/\B(?=(\d{3})+(?!\d))/g, "."); };
  var hitung = function () {
    var tunai = metode.value === "TUNAI";
    grup.hidden = !tunai; info.hidden = tunai;
    var b = tunai ? (parseInt(bayar.value, 10) || 0) : total;
    kemb.textContent = rp(Math.max(b - total, 0));
    if (total > 0) btn.disabled = tunai && b < total;
  };
  metode.addEventListener("change", hitung);
  bayar.addEventListener("input", hitung);
  document.getElementById("uang-pas").addEventListener("click", function () { bayar.value = total; hitung(); });
  hitung();
}
