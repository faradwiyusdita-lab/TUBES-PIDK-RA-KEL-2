"""Web sederhana: klik tahun untuk melihat sebaran padi Lampung + regresi linier berganda."""
import json
import pandas as pd
import statsmodels.api as sm

TAHUN = [2023, 2024, 2025]

# 1. Baca data (dua baris header: nama variabel, lalu tahun)
raw = pd.read_csv("data/padi_lampung.csv", skiprows=2, header=None)
data = []
for i, th in enumerate(TAHUN):
    data.append(pd.DataFrame({
        "wilayah": raw[0].str.strip(), "tahun": th,
        "luas": raw[1 + i], "produksi": raw[4 + i], "hujan": raw[7 + i]}))
df = pd.concat(data, ignore_index=True)

# 2. Samakan nama wilayah CSV dengan peta
geo = json.load(open("data/lampung.geojson"))
kunci = lambda s: s.upper().replace("KOTA ", "").replace(" ", "")
kode = {kunci(f["properties"]["nama"]): f["properties"]["kode"] for f in geo["features"]}
df["kode"] = df["wilayah"].map(lambda s: kode.get(kunci(s)))
assert df["kode"].notna().all(), "Ada wilayah yang tidak cocok dengan peta"

# 3. Regresi linier berganda: Y = b0 + b1*X1 + b2*X2
X = sm.add_constant(df[["luas", "hujan"]])
model = sm.OLS(df["produksi"], X).fit()
df["prediksi"] = model.predict(X).round(0)
df["residual"] = df["produksi"] - df["prediksi"]
b = model.params

# Titik label nama: pusat poligon terluas tiap wilayah
def pusat(geom):
    poligon = [geom["coordinates"]] if geom["type"] == "Polygon" else geom["coordinates"]
    terbaik = (0, 0, 0)
    for p in poligon:
        xy = p[0]
        a = cx = cy = 0
        for (x1, y1, *_), (x2, y2, *_) in zip(xy, xy[1:] + xy[:1]):
            k = x1 * y2 - x2 * y1
            a += k; cx += (x1 + x2) * k; cy += (y1 + y2) * k
        if abs(a) > terbaik[0]:
            terbaik = (abs(a), cx / (3 * a), cy / (3 * a))
    return terbaik[1], terbaik[2]

nama = dict(zip(df["kode"], df["wilayah"]))
titik = [(nama[f["properties"]["kode"]], *pusat(f["geometry"])) for f in geo["features"]]

# 4. Gambar peta (SVG) dari batas wilayah
def cincin(geom):
    poligon = [geom["coordinates"]] if geom["type"] == "Polygon" else geom["coordinates"]
    return [r for p in poligon for r in p]

semua = [t for f in geo["features"] for r in cincin(f["geometry"]) for t in r]
x0, x1 = min(t[0] for t in semua), max(t[0] for t in semua)
y0, y1 = min(t[1] for t in semua), max(t[1] for t in semua)
skala = 800 / (x1 - x0)

def xy(lon, lat):
    return f"{(lon - x0) * skala:.1f},{(y1 - lat) * skala:.1f}"

bentuk = ""
for f in geo["features"]:
    d = "".join("M" + "L".join(xy(*t[:2]) for t in r) + "Z" for r in cincin(f["geometry"]))
    bentuk += f'<path data-kode="{f["properties"]["kode"]}" d="{d}"><title></title></path>'
# Wilayah kecil: label digeser keluar dan diberi garis penunjuk (dx, dy)
geser = {"Kota Metro": (220, -35), "Kota Bandar Lampung": (150, 160),
         "Pesawaran": (-10, 165), "Pesisir Barat": (-45, 75)}
kode_nama = {n: k for k, n in nama.items()}
for n, lon, lat in titik:
    x, y = map(float, xy(lon, lat).split(","))
    dx, dy = geser.get(n, (0, 0))
    if dx or dy:
        bentuk += f'<line x1="{x}" y1="{y}" x2="{x + dx}" y2="{y + dy - 8}"/>'
    pendek = n.replace("Kota ", "")
    bentuk += (f'<text x="{x + dx}" y="{y + dy}">{pendek}'
               f'<tspan class="angka" data-angka="{kode_nama[n]}" x="{x + dx}" dy="17"></tspan></text>')
peta = f'<svg id="peta" viewBox="-10 -10 880 {(y1 - y0) * skala + 30:.0f}" role="img" aria-label="Peta produksi padi Lampung">{bentuk}</svg>'

baris = df[["wilayah", "tahun", "kode", "luas", "produksi", "hujan", "prediksi"]].to_dict("records")
isi = json.dumps({"baris": baris, "maks": int(df["produksi"].max())})

html = """<!doctype html><html lang="id"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Padi Lampung</title>
<style>
body{font-family:system-ui,sans-serif;max-width:860px;margin:auto;padding:16px;background:#fff;color:#1d2b1f}
h1{font-size:1.5rem;text-align:center}
nav{display:flex;gap:8px;justify-content:center;margin:16px 0}
button{font:inherit;font-weight:600;padding:10px 28px;border:2px solid #2f6b3a;border-radius:8px;background:#fff;color:#2f6b3a;cursor:pointer}
button[aria-pressed=true]{background:#2f6b3a;color:#fff}
#peta{width:100%;height:auto;display:block}
path{stroke:#fff;stroke-width:1.2}
text{font-size:13px;text-anchor:middle;paint-order:stroke;stroke:#fff;stroke-width:3px;fill:#111;pointer-events:none}
.angka{font-size:15px;font-weight:700}
line{stroke:#8a958c;stroke-width:1}
.legenda{display:flex;align-items:center;gap:8px;justify-content:center;font-size:.85rem;margin-bottom:12px}
.legenda i{width:180px;height:10px;background:linear-gradient(90deg,#eef5c4,#14532d)}
#total{text-align:center;font-size:1.1rem}
.gulir{overflow-x:auto}
table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}
th,td{padding:7px 8px;border-bottom:1px solid #ddd;text-align:right;white-space:nowrap}
th:first-child,td:first-child{text-align:left}
details{margin:20px 0}summary{cursor:pointer;font-weight:600}
</style></head><body>
<h1>Sebaran Produksi Padi Lampung</h1>
<nav id="tahun"></nav>
<p id="total"></p>
__PETA__
<div class="legenda">Produksi sedikit<i></i>banyak (angka dalam ton)</div>
<div class="gulir"><table><thead><tr><th>Kabupaten/Kota</th><th>Luas panen (ha)</th><th>Curah hujan (mm)</th><th>Produksi (ton)</th><th>Prediksi (ton)</th></tr></thead><tbody id="isi"></tbody></table></div>
<details><summary>Regresi linier berganda</summary>
<p>Y = __B0__ + (__B1__) X1 + (__B2__) X2</p>
<p>Y = produksi (ton), X1 = luas panen (ha), X2 = curah hujan (mm)</p>
<p>R² = __R2__. Nilai p: luas panen __P1__, curah hujan __P2__. Model memakai data tiga tahun sekaligus.</p></details>
<script>
const D = __DATA__;
const f = n => Math.round(n).toLocaleString("id-ID");
function tampil(th) {
  const d = D.baris.filter(r => r.tahun === th).sort((a, b) => b.produksi - a.produksi);
  document.querySelectorAll("button").forEach(b => b.setAttribute("aria-pressed", b.textContent == th));
  total.textContent = "Total produksi " + th + ": " + f(d.reduce((s, r) => s + r.produksi, 0)) + " ton";
  isi.innerHTML = d.map(r => "<tr><td>" + r.wilayah + "</td><td>" + f(r.luas) + "</td><td>" + r.hujan + "</td><td>" + f(r.produksi) + "</td><td>" + f(r.prediksi) + "</td></tr>").join("");
  d.forEach(r => {
    const p = document.querySelector('path[data-kode="' + r.kode + '"]');
    const t = Math.sqrt(r.produksi / D.maks);
    p.style.fill = "rgb(" + [238, 245, 196].map((a, i) => Math.round(a + ([20, 83, 45][i] - a) * t)).join() + ")";
    document.querySelector('[data-angka="' + r.kode + '"]').textContent = f(r.produksi);
    p.firstChild.textContent = r.wilayah + ": " + f(r.produksi) + " ton";
  });
}
[2023, 2024, 2025].forEach(th => {
  const b = document.createElement("button");
  b.textContent = th; b.onclick = () => tampil(th); tahun.append(b);
});
tampil(2025);
</script></body></html>"""

ganti = {"__PETA__": peta, "__DATA__": isi,
         "__B0__": f"{b['const']:,.2f}", "__B1__": f"{b['luas']:,.4f}", "__B2__": f"{b['hujan']:,.4f}",
         "__R2__": f"{model.rsquared:.4f}", "__P1__": f"{model.pvalues['luas']:.3g}",
         "__P2__": f"{model.pvalues['hujan']:.3f}"}
for k, v in ganti.items():
    html = html.replace(k, v)
open("docs/index.html", "w", encoding="utf-8").write(html)
print(model.summary())
