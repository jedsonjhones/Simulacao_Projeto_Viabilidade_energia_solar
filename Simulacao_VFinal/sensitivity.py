# -*- coding: utf-8 -*-
import os, pandas as pd, numpy as np, matplotlib.pyplot as plt
from utils_econ import compute_econ
from config import (DC_CAPACITY_KW, CAPEX_PER_KW, RETAIL_TARIFF_R_PER_KWH, ANNUAL_DEGRADATION, DISCOUNT_RATE, PROJECT_LIFE_YEARS, FIXED_OPEX_PER_KW_PER_YEAR, VARIABLE_OPEX_PER_MWH, SELF_CONSUMPTION_SHARE)
OUTDIR="outputs"; os.makedirs(OUTDIR, exist_ok=True)
def run(summary_csv: str, param: str = "CAPEX", pct: float = 0.2):
    df = pd.read_csv(summary_csv)
    if param not in {"CAPEX","TARIFA","DEGR"}: raise SystemExit("param deve ser CAPEX, TARIFA ou DEGR")
    vs = {"-20%": 1-pct, "Base": 1.0, "+20%": 1+pct}
    rows=[]
    for _, r in df.iterrows():
        annual = r["annual_ac_kwh"]
        res={}
        for k,m in vs.items():
            capex = CAPEX_PER_KW; tarifa=RETAIL_TARIFF_R_PER_KWH; degr=ANNUAL_DEGRADATION
            if param=="CAPEX": capex = CAPEX_PER_KW*m
            if param=="TARIFA": tarifa = RETAIL_TARIFF_R_PER_KWH*m
            if param=="DEGR": degr = ANNUAL_DEGRADATION*m
            econ = compute_econ(annual, DC_CAPACITY_KW, capex, tarifa, degr, DISCOUNT_RATE, PROJECT_LIFE_YEARS, FIXED_OPEX_PER_KW_PER_YEAR, VARIABLE_OPEX_PER_MWH, SELF_CONSUMPTION_SHARE)
            res[k]=econ
        rows.append({"city":r["city"],"lcoe_-20":res["-20%"]["lcoe"],"lcoe_base":res["Base"]["lcoe"],"lcoe_+20":res["+20%"]["lcoe"],"npv_-20":res["-20%"]["npv"],"npv_base":res["Base"]["npv"],"npv_+20":res["+20%"]["npv"]})
    out=pd.DataFrame(rows); csv=os.path.join(OUTDIR,f"sens_{param.lower()}.csv"); out.to_csv(csv,index=False)
    avg={"-20%":out["lcoe_-20"].mean(),"Base":out["lcoe_base"].mean(),"+20%":out["lcoe_+20"].mean()}
    plt.figure(); plt.bar(list(avg.keys()), list(avg.values())); plt.title(f"Sensibilidade de LCOE — {param} (média)"); plt.ylabel("R$/kWh"); plt.tight_layout(); plt.savefig(os.path.join(OUTDIR,f"sens_{param.lower()}_lcoe_tornado.png")); plt.close()
    print("[OK] Sensibilidade",param,"=>",csv)
if __name__=="__main__":
    import argparse; ap=argparse.ArgumentParser()
    ap.add_argument("--summary", default="outputs/summary_2024.csv"); ap.add_argument("--param", choices=["CAPEX","TARIFA","DEGR"], default="CAPEX"); ap.add_argument("--pct", type=float, default=0.2)
    a=ap.parse_args(); run(a.summary, a.param, a.pct)
