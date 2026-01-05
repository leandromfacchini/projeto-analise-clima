# %%
import matplotlib.pyplot as plt
import numpy as np
import requests
import pandas as pd

# %%


def fetch_nasa_power(lat, lon, start=2000, end=2024):
    url = "https://power.larc.nasa.gov/api/temporal/monthly/point"
    params = {
        "latitude": lat,
        "longitude": lon,
        "start": start,
        "end": end,
        "community": "AG",
        "parameters": "T2M,PRECTOTCORR",
        "format": "JSON"
    }
    r = requests.get(url, params=params, timeout=60)
    r.raise_for_status()
    return r.json()["properties"]["parameter"]
# %%


def valid_month_keys(keys):
    """Mantém somente chaves YYYYMM com MM de 01 a 12."""
    out = []
    for k in keys:
        s = str(k)
        if len(s) != 6 or not s.isdigit():
            continue
        mm = int(s[4:6])
        if 1 <= mm <= 12:
            out.append(s)
    return sorted(out)

# %%


ufs = {
    "SP": (-23.55, -46.63),
    "RJ": (-22.91, -43.17),
    "MG": (-19.92, -43.94),
    "ES": (-20.32, -40.34)
}

dfs = []

# %%

for uf, (lat, lon) in ufs.items():
    data = fetch_nasa_power(lat, lon)

    t2m = data["T2M"]
    pr = data["PRECTOTCORR"]

    keys = valid_month_keys(set(t2m.keys()) & set(pr.keys()))

    df = pd.DataFrame({
        "date": pd.to_datetime(keys, format="%Y%m"),
        "temp_media": [t2m[k] for k in keys],
        "chuva": [pr[k] for k in keys],
        "uf": uf
    })

    dfs.append(df)

# %%

clima_sudeste = pd.concat(dfs, ignore_index=True).sort_values(["uf", "date"])
clima_sudeste.head()

# %%

clima_mg = clima_sudeste[clima_sudeste["uf"] == "MG"]
clima_mg
# %%

mg = (clima_sudeste
      .query("uf == 'MG'")
      .sort_values("date")
      .reset_index(drop=True)
      )
mg

# %%

# agregado mensal

sudeste_mensal = (
    clima_sudeste
    .groupby("date", as_index=False)
    .agg({
        "temp_media": "mean",
        "chuva": "mean"  # média regional mensal
    }).sort_values("date")
)

sudeste_mensal.head()

# %%

# agregado anual

sudeste_anual = (
    sudeste_mensal.set_index("date")
    .resample("Y")
    .agg({
        "temp_media": "mean",
        "chuva": "sum"
    })
    .reset_index()
)

sudeste_anual["ano"] = sudeste_anual["date"].dt.year
sudeste_anual

# %%


x = sudeste_anual["ano"].values
y = sudeste_anual["temp_media"].values

coef = np.polyfit(x, y, 1)

trend_ano = coef[0]        # inclinação (°C por ano)
trend_decada = trend_ano * 10

trend_decada
# %%

plt.plot(sudeste_anual["ano"], sudeste_anual["temp_media"],
         marker="o", label="Observado")
plt.plot(sudeste_anual["ano"], trend_ano * sudeste_anual["ano"] + coef[1],
         linestyle="--", label="Tendência")

plt.title("Temperatura Média Anual — Sudeste (Tendência)")
plt.xlabel("Ano")
plt.ylabel("°C")
plt.legend()
plt.grid(True)
plt.show()


# %%

plt.bar(sudeste_anual["ano"], sudeste_anual["chuva"])
plt.title("Precipitação Anual — Sudeste")
plt.xlabel("Ano")
plt.ylabel("mm")
plt.show()

# %%

# anos mais quentes
sudeste_anual.sort_values("temp_media", ascending=False).head(5)

# %%

# anos mais secos

sudeste_anual.sort_values("chuva").head(5)

# %%

plt.scatter(
    sudeste_anual["temp_media"],
    sudeste_anual["chuva"]
)
plt.xlabel("Temperatura média anual (°C)")
plt.ylabel("Chuva anual (mm)")
plt.title("Sudeste — Temperatura vs Precipitação")
plt.grid(True)
plt.show()

# %%

sudeste_mensal["mes"] = sudeste_mensal["date"].dt.month
sudeste_mensal.groupby("mes")["temp_media"].mean()

# %%

# anos mais quentes
sudeste_anual.sort_values("temp_media", ascending=False).head(5)

# anos mais secos
sudeste_anual.sort_values("chuva").head(5)

# %%
