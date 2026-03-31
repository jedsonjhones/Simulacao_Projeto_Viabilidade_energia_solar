# -*- coding: utf-8 -*-
import os, numpy as np, pandas as pd, matplotlib.pyplot as plt
from capitals import capitals
from config import YEAR
from data_fetch import fetch_nasa_power_hourly
from model import simulate_point
OUTDIR="outputs/tilt_curves"; os.makedirs(OUTDIR, exist_ok=True)
def slug(s): return (s.replace(" ","_").replace("ã","a").replace("á","a").replace("â","a").replace("ê","e").replace("é","e").replace("í","i").replace("ó","o").replace("ú","u").replace("ç","c").replace("õ","o"))
def main(step=5.0, limit=None):
    tz="America/Fortaleza"; items=list(capitals.items())
    if limit: items=items[:int(limit)]
    summary=[]
    for city,(lat,lon) in items:
        w=fetch_nasa_power_hourly(lat,lon,YEAR,city)
        tilts=np.arange(0.0, abs(lat)+15.0+0.1, float(step))
        rows=[]
        for t in tilts:
            sim=simulate_point(lat,lon,tz,w,f"{city} (tilt={t})", override_tilt_deg=float(t))
            e=sim["p_ac_w"].sum()/1000.0
            rows.append({"tilt_deg":float(t),"annual_ac_kwh":float(e)})
        df=pd.DataFrame(rows).sort_values("tilt_deg"); best=df.loc[df["annual_ac_kwh"].idxmax()]
        s=slug(city); df.to_csv(os.path.join(OUTDIR,f"tilt_curve_{s}_{YEAR}.csv"), index=False)
        plt.figure(); plt.plot(df["tilt_deg"], df["annual_ac_kwh"], marker="o"); plt.axvline(best["tilt_deg"], linestyle="--")
        plt.title(f"Energia Anual vs Tilt — {city} ({YEAR})"); plt.xlabel("Tilt (graus)"); plt.ylabel("Energia anual (kWh)"); plt.tight_layout()
        plt.savefig(os.path.join(OUTDIR,f"tilt_curve_{s}_{YEAR}.png")); plt.close()
        summary.append({"city":city,"tilt_best_deg":float(best["tilt_deg"]),"energy_kwh":float(best["annual_ac_kwh"])})
    out=pd.DataFrame(summary).sort_values("energy_kwh",ascending=False); out.to_csv(os.path.join(OUTDIR,f"tilt_curves_summary_{YEAR}.csv"), index=False)
    print("[OK] Tilt curves em", OUTDIR)
if __name__=="__main__":
    import argparse; ap=argparse.ArgumentParser(); ap.add_argument("--step", type=float, default=5.0); ap.add_argument("--limit", type=int, default=None)
    a=ap.parse_args(); main(a.step, a.limit)
