
from flask import Flask, render_template, request, redirect, url_for, flash, send_file
import pandas as pd
import numpy as np
import statsmodels.api as sm
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
from io import BytesIO
import os

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "lampung-dashboard-dev")
DATA_PATH = os.path.join("data", "data_pertanian_lampung.csv")
os.makedirs("data", exist_ok=True)

# Dataset standar yang diterima:
# kabupaten_kota,tahun,luas_panen_ha,curah_hujan_mm,produksi_ton
def load_data(file_obj=None):
    df = pd.read_csv(file_obj if file_obj is not None else DATA_PATH)
    df.columns = [str(c).strip().lower() for c in df.columns]
    # Alias nama kolom umum agar file CSV lebih mudah digunakan
    aliases = {
        "kabupaten/kota":"kabupaten_kota", "kabupaten_kota":"kabupaten_kota",
        "tahun":"tahun", "luas panen":"luas_panen_ha",
        "luas_panen":"luas_panen_ha", "luas_panen_ha":"luas_panen_ha",
        "curah hujan":"curah_hujan_mm", "curah_hujan":"curah_hujan_mm",
        "curah_hujan_mm":"curah_hujan_mm", "produksi":"produksi_ton",
        "produksi padi":"produksi_ton", "produksi_ton":"produksi_ton"
    }
    df = df.rename(columns={c: aliases.get(c,c) for c in df.columns})
    required = ["kabupaten_kota","tahun","luas_panen_ha","curah_hujan_mm","produksi_ton"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError("Kolom belum lengkap: " + ", ".join(missing) +
          ". Gunakan format CSV contoh yang disediakan (satu baris per kabupaten/kota per tahun).")
    for c in ["tahun","luas_panen_ha","curah_hujan_mm","produksi_ton"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df = df.dropna(subset=required).copy()
    df["tahun"] = df["tahun"].astype(int)
    if (df[["luas_panen_ha","curah_hujan_mm","produksi_ton"]] < 0).any().any():
        raise ValueError("Nilai luas panen, curah hujan, dan produksi tidak boleh negatif.")
    if len(df) < 8:
        raise ValueError("Data terlalu sedikit untuk pemodelan dan pengujian.")
    return df.sort_values(["tahun","kabupaten_kota"])

def analyze(df):
    # Split acak dengan seed tetap agar hasil dapat direproduksi.
    # Untuk tujuan peramalan tahun mendatang, gunakan split berdasarkan waktu.
    X = df[["luas_panen_ha","curah_hujan_mm"]].astype(float).copy()
    # Skala fitur untuk kestabilan numerik dan interpretasi koefisien
    X["luas_panen_1000ha"] = X.pop("luas_panen_ha") / 1000
    X["curah_hujan_100mm"] = X.pop("curah_hujan_mm") / 100
    X = sm.add_constant(X)
    y = df["produksi_ton"].astype(float)
    test_n = max(2, int(round(len(df)*0.2)))
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=test_n, random_state=42)
    model = sm.OLS(ytr, Xtr).fit()
    pred = model.predict(Xte)
    residual = yte - pred
    metrics = {
      "mae": float(mean_absolute_error(yte,pred)),
      "mse": float(mean_squared_error(yte,pred)),
      "rmse": float(np.sqrt(mean_squared_error(yte,pred))),
      "r2": float(r2_score(yte,pred))
    }
    all_pred = model.predict(X)
    result = df.copy()
    result["prediksi_ton"] = all_pred
    result["residual_ton"] = result["produksi_ton"] - result["prediksi_ton"]
    result["kelompok"] = "Latih"
    result.loc[Xte.index, "kelompok"] = "Uji"
    coef = [
      {"nama":"Konstanta","nilai":float(model.params["const"]),"makna":"Nilai dasar model saat kedua prediktor bernilai nol."},
      {"nama":"Luas panen (per 1.000 ha)","nilai":float(model.params["luas_panen_1000ha"]),"makna":"Perubahan estimasi produksi untuk tambahan 1.000 ha, dengan curah hujan tetap."},
      {"nama":"Curah hujan (per 100 mm)","nilai":float(model.params["curah_hujan_100mm"]),"makna":"Perubahan estimasi produksi untuk tambahan 100 mm, dengan luas panen tetap."}
    ]
    return model, metrics, result, coef, list(Xte.index)

@app.route("/", methods=["GET","POST"])
def index():
    try:
        if request.method == "POST":
            f = request.files.get("csv_file")
            if not f or not f.filename.lower().endswith(".csv"):
                raise ValueError("Pilih file CSV terlebih dahulu.")
            df = load_data(f)
            f.stream.seek(0)
            f.save(DATA_PATH)
            flash("CSV berhasil dimuat dan dianalisis.", "success")
        else:
            if not os.path.exists(DATA_PATH):
                return render_template("index.html", empty=True)
            df = load_data()
        model, metrics, result, coef, test_idx = analyze(df)
        selected_year = request.args.get("tahun", "semua")
        view = result if selected_year == "semua" else result[result.tahun == int(selected_year)]
        years = sorted(result.tahun.unique().tolist())
        table = view.sort_values(["tahun","kabupaten_kota"]).to_dict("records")
        # Data grafik agregat per tahun
        yearly = result.groupby("tahun",as_index=False).agg(
          aktual=("produksi_ton","sum"), estimasi=("prediksi_ton","sum"))
        regions = view.groupby("kabupaten_kota",as_index=False).agg(
          aktual=("produksi_ton","sum"), estimasi=("prediksi_ton","sum"),
          hujan=("curah_hujan_mm","mean"), luas=("luas_panen_ha","sum"))
        return render_template("index.html", empty=False, rows=table, years=years,
          selected_year=selected_year, metrics=metrics, coef=coef,
          r2_model=float(model.rsquared), adj_r2=float(model.rsquared_adj),
          n=len(df), n_train=len(df)-len(test_idx), n_test=len(test_idx),
          yearly=yearly.to_dict("records"), regions=regions.to_dict("records"),
          summary=model.summary().as_text())
    except Exception as e:
        flash(str(e), "error")
        return render_template("index.html", empty=not os.path.exists(DATA_PATH))

@app.route("/template")
def template():
    csv = "kabupaten_kota,tahun,luas_panen_ha,curah_hujan_mm,produksi_ton\nKabupaten A,2023,12000,1800,65000\nKabupaten A,2024,12500,1750,68000\nKabupaten A,2025,13000,1900,70000\nKabupaten B,2023,9000,1600,42000\nKabupaten B,2024,9500,1700,45000\nKabupaten B,2025,9700,1650,46000\nKabupaten C,2023,7000,1500,30000\nKabupaten C,2024,7200,1550,31000\nKabupaten C,2025,7500,1600,33000\n"
    return send_file(BytesIO(csv.encode("utf-8-sig")), mimetype="text/csv",
      as_attachment=True, download_name="template_data_pertanian.csv")

if __name__ == "__main__":
    app.run(debug=True)
