import argparse
import os
import warnings

import pandas as pd
import geopandas as gpd
from shapely.geometry import Point
import matplotlib.pyplot as plt


def try_load_brazil_polygon():
    """
    Tenta carregar o polígono do Brasil a partir do Natural Earth.
    Se falhar (offline/URL mudou), retorna None e seguimos só com os pontos.
    """
    urls = [
  
        "zip+https://naturalearth.s3.amazonaws.com/50m_cultural/ne_50m_admin_0_countries.zip!ne_50m_admin_0_countries.shp",

        "zip+https://naturalearth.s3.amazonaws.com/110m_cultural/ne_110m_admin_0_countries.zip!ne_110m_admin_0_countries.shp",
    ]
    for url in urls:
        try:
            world = gpd.read_file(url)
            br = world[world["ADMIN"].str.contains("Brazil", case=False, na=False)].copy()
            # Em alguns releases, a coluna pode chamar "NAME" ao invés de "ADMIN"
            if br.empty and "NAME" in world.columns:
                br = world[world["NAME"].str.contains("Brazil", case=False, na=False)].copy()
            if not br.empty:
                br = br.to_crs(4326)
                return br.dissolve()  # um único polígono
        except Exception as e:
            warnings.warn(f"[maps] Falhou carregar Brasil de {url}: {e}")
    return None


def ensure_outputs_dir():
    outdir = "outputs"
    os.makedirs(outdir, exist_ok=True)
    return outdir


def plot_points_map(base_ax, gdf_points, column, title, cmap="viridis", legend_label=None):
    """
    Plota os pontos coloridos pelo atributo 'column'.
    Se base_ax é None, cria uma nova figura/ax.
    """
    if base_ax is None:
        fig, ax = plt.subplots(figsize=(8, 6))
    else:
        ax = base_ax

    # pontos
    gdf_points.plot(
        ax=ax,
        column=column,
        cmap=cmap,
        markersize=60,
        legend=True,
        alpha=0.9,
        edgecolor="black",
        linewidth=0.3,
    )

    # rótulos das capitais
    for _, row in gdf_points.iterrows():
        ax.text(
            row.geometry.x + 0.2,
            row.geometry.y + 0.2,
            row["city"],
            fontsize=7,
        )

    ax.set_title(title)
    ax.set_xlabel("Longitude")
    ax.set_ylabel("Latitude")
    ax.set_aspect("equal", adjustable="datalim")
    if legend_label:
        leg = ax.get_legend()
        if leg is not None:
            leg.set_title(legend_label)
    return ax

# Main

def plot_maps(summary_csv):
    outdir = ensure_outputs_dir()

    # 1) Lê o summary e cria GeoDataFrame dos pontos
    df = pd.read_csv(summary_csv)
    # Espera colunas: city, lat, lon, specific_yield_kwh_per_kwp, lcoe_r_per_kwh,
    # simple_payback_years, co2_avoided_year1_kg (as usadas no seu pipeline)
    expected_cols = {
        "city",
        "lat",
        "lon",
        "specific_yield_kwh_per_kwp",
        "lcoe_r_per_kwh",
        "simple_payback_years",
        "co2_avoided_year1_kg",
    }
    missing = expected_cols - set(df.columns)
    if missing:
        raise ValueError(
            f"O CSV {summary_csv} não contém as colunas: {sorted(missing)}.\n"
            f"Colunas encontradas: {sorted(df.columns)}"
        )

    gdf_points = gpd.GeoDataFrame(
        df,
        geometry=[Point(xy) for xy in zip(df["lon"], df["lat"])],
        crs="EPSG:4326",
    )

    # 2) Tenta carregar o polígono do Brasil (opcional)
    br = try_load_brazil_polygon()

    # 3) Faz os 4 mapas
    maps = [
        ("specific_yield_kwh_per_kwp", "Energia específica (kWh/kWp)", "map_specific_yield.png", "viridis",
         "Specific yield — kWh/kWp"),
        ("lcoe_r_per_kwh", "LCOE (R$/kWh)", "map_lcoe.png", "plasma", "R$/kWh"),
        ("simple_payback_years", "Payback (anos)", "map_payback.png", "magma", "Anos"),
        ("co2_avoided_year1_kg", "CO₂ evitado ano 1 (kg)", "map_co2.png", "Greens", "kg CO₂"),
    ]

    for col, title, fname, cmap, leg_title in maps:
        fig, ax = plt.subplots(figsize=(9, 8))
        # base do Brasil (se disponível)
        if br is not None:
            br.plot(ax=ax, color="#f5f5f5", edgecolor="black", linewidth=0.5)
        else:
            warnings.warn("[maps] Sem base do Brasil; plotando somente pontos.")

        plot_points_map(
            ax, gdf_points, column=col, title=title, cmap=cmap, legend_label=leg_title
        )
        plt.tight_layout()
        outpath = os.path.join(outdir, fname)
        plt.savefig(outpath, dpi=150)
        plt.close(fig)
        print(f"[OK] Salvo {outpath}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--summary", default="outputs/summary_2024.csv",
                    help="Caminho para o CSV com o resumo (default: outputs/summary_2024.csv)")
    args = ap.parse_args()
    plot_maps(args.summary)
