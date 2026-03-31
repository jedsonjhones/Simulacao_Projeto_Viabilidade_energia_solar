# -*- coding: utf-8 -*-
import os, pandas as pd
from capitals import capitals
from config import YEAR
from data_fetch import fetch_nasa_power_hourly
from model import simulate_point
OUTDIR="outputs"; os.makedirs(OUTDIR, exist_ok=True)
def main(summary_csv="outputs/summary_2024.csv", limit=None):
    df=pd.read_csv(summary_csv); tz="America/Fortaleza"
    best_by_city={r["city"]: r["annual_ac_kwh"] for _, r in df.iterrows()}
    tilt_opt_by_city={r["city"]: r.get("tilt_opt_deg", float("nan")) for _, r in df.iterrows()}
    rows=[]; items=list(capitals.items())
    if limit: items=items[:int(limit)]
    for city,(lat,lon) in items:
        w=fetch_nasa_power_hourly(lat,lon,YEAR,city)
        sim_lat=simulate_point(lat,lon,tz,w,f"{city} (tilt=|lat|)", override_tilt_deg=abs(lat))
        e_lat=sim_lat["p_ac_w"].sum()/1000.0
        e_opt=best_by_city.get(city, float("nan"))
        rows.append({"city":city,"lat":lat,"tilt_abs_lat":abs(lat),"tilt_opt_deg_summary":tilt_opt_by_city.get(city,float("nan")),"energy_lat_kwh":e_lat,"energy_opt_kwh":e_opt,"gain_vs_lat_kwh":(e_opt-e_lat),"gain_vs_lat_pct":((e_opt-e_lat)/e_lat*100.0) if e_lat>0 else float("nan")})
    out=pd.DataFrame(rows).sort_values("gain_vs_lat_pct", ascending=False); csv=os.path.join(OUTDIR,f"tilt_compare_lat_vs_opt_{YEAR}.csv"); out.to_csv(csv,index=False); print("[OK] Comparativo salvo em", csv)
if __name__=="__main__":
    import argparse; ap=argparse.ArgumentParser(); ap.add_argument("--summary", default="outputs/summary_2024.csv"); ap.add_argument("--limit", type=int, default=None)
    a=ap.parse_args(); main(a.summary, a.limit)
