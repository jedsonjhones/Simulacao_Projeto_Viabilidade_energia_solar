# -*- coding: utf-8 -*-
import os, json, argparse, pandas as pd
from tqdm import tqdm
from capitals import capitals
from config import YEAR, DC_CAPACITY_KW
from data_fetch import fetch_nasa_power_hourly
from model import simulate_point
from tilt_optimizer import optimize_tilt
from econ import lcoe_npv_payback
OUTDIR="outputs"; TARIFFS_JSON="tariffs.json"; os.makedirs(OUTDIR, exist_ok=True)
def load_tariffs():
    if os.path.exists(TARIFFS_JSON):
        with open(TARIFFS_JSON,"r",encoding="utf-8") as f: return json.load(f)
    return {}
def main(limit=None, optimize=True, tilt_step=5.0):
    tariffs=load_tariffs(); rows=[]; items=list(capitals.items())
    if limit: items=items[:limit]
    for city,(lat,lon) in tqdm(items, desc="Processing capitals"):
        print(f"\n=== {city} ===")
        try: weather = fetch_nasa_power_hourly(lat,lon,YEAR,city)
        except Exception as e: print(f"[WARN] Failed to fetch NASA POWER for {city}: {e}"); continue
        tz="America/Fortaleza"
        if optimize:
            best_tilt,best_e=optimize_tilt(lat,lon,tz,weather,city,step_deg=tilt_step)
            print(f"[{city}] Tilt ótimo: {best_tilt}° | Energia: {best_e:.1f} kWh")
            sim=simulate_point(lat,lon,tz,weather,city,override_tilt_deg=best_tilt); annual=best_e
        else:
            sim=simulate_point(lat,lon,tz,weather,city); annual = sim["p_ac_w"].sum()/1000.0
        ghi_kwhm2 = weather["GHI"].sum()/1000.0
        pr_proxy = annual/(DC_CAPACITY_KW*ghi_kwhm2) if ghi_kwhm2>0 else float("nan")
        slug=(city.replace(" ","_").replace("ã","a").replace("á","a").replace("â","a").replace("ê","e").replace("é","e").replace("í","i").replace("ó","o").replace("ú","u").replace("ç","c").replace("õ","o"))
        sim.to_csv(os.path.join(OUTDIR,f"{slug}_{YEAR}_timeseries.csv"), index_label="timestamp_utc")
        tariff=tariffs.get(city, None); econ=lcoe_npv_payback(annual, DC_CAPACITY_KW, tariff_r_per_kwh=tariff)
        rows.append({"city":city,"lat":lat,"lon":lon,"year":YEAR,"annual_ac_kwh":annual,"specific_yield_kwh_per_kwp":annual/DC_CAPACITY_KW,"performance_ratio_proxy":pr_proxy,"tilt_opt_deg":sim.attrs.get('tilt_deg',float('nan')),"inverter_name":sim.attrs.get('inverter',''),"inverter_paco_w":sim.attrs.get('inverter_paco_w',float('nan')),**econ})
    if not rows: print("Nenhuma cidade processada."); return
    df=pd.DataFrame(rows).sort_values("specific_yield_kwh_per_kwp", ascending=False)
    path=os.path.join(OUTDIR,f"summary_{YEAR}.csv"); df.to_csv(path,index=False); print("Saved summary to",path); print(df.head(10))
    try:
        from viz import charts; charts(path, OUTDIR)
        from report_generator import make_markdown, make_html
        print("Saved reports:", make_markdown(path, os.path.join(OUTDIR,"report.md")), make_html(path, os.path.join(OUTDIR,"report.html")))
    except Exception as e: print("[WARN] Charts/report:", e)
if __name__=="__main__":
    p=argparse.ArgumentParser(); p.add_argument("--limit", type=int, default=None); p.add_argument("--no-opt", action="store_true"); p.add_argument("--tilt-step", type=float, default=5.0)
    a=p.parse_args(); main(limit=a.limit, optimize=(not a.no_opt), tilt_step=a.tilt_step)
